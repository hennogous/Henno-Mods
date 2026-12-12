"""Recover a matched game whose original spectator dies during ordinary autoplay."""
from pathlib import Path
import re
import shutil
import time

from driver import load, native_inventory, read, require, sha, write_json
from full_game_controller.checkpoint import archive_autosave_window
from full_game_controller.transport import MissingAcknowledgment


def archive_for_recovery(out, recovery_file, saves=None, *, stalled_handoff=False):
    """Keep the original attempt and prepare a verified five-turn restart.

    A defeated return seat and a blocked observer handoff have different
    restart boundaries. A blocked turn can reproduce the same popup on
    load. Roll back before it and let the continuous observer play through.
    """
    out = Path(out)
    closed = out/'session-closed.json'
    require(closed.is_file() and load(closed)['verified'] and not native_inventory(),
            'The interrupted session must close and restore settings before recovery')
    if stalled_handoff:
        status=load(out/'live-status.json')
        require(not recovery_file.exists() and not (out/'measured.json').exists()
                and load(out/'preferences-restored.json')['verified']
                and status['active'] and status['remaining']==5 and status['turn']%5==0
                and status['target']==status['turn']+5 and status['local_player']==-1
                and not status['player0_human'], 'Expected an interrupted five-turn observer handoff')
        event=dict(last_live_turn=status['turn']-1,autosaves=[])
    else:
        event = load(out/'observer-eliminated.json')
    last_live = event['last_live_turn']
    require(last_live is not None, 'No live observer turn was recorded')
    last_resume_turn = min(last_live,load(out/'protocol.json')['turn']-1)

    log = read(out/'Lua.log')
    previous = out/'previous-Lua.log'
    if previous.is_file():
        # A manually resumed arm can be interrupted again. Retain the
        # original measurement prefix when cutting a new save boundary.
        log = read(previous) + log
    clocks = {int(turn) for turn in re.findall(r'CSC_GUIDANCE_CLOCK\s+(\d+)\s+[\d.]+',log)}
    services = {int(turn) for turn in re.findall(r'CSC_MILESTONE_SERVICE_END\s+(\d+)\b',log)}
    measured = {turn for turn in clocks & services if 5<=turn<=last_resume_turn and turn%5==0}

    def eligible(rows):
        return [row for row in rows if row['status']=='archived' and row['turn'] in measured]

    candidates = eligible(event['autosaves'])
    if not candidates and saves is not None and measured:
        # A launcher already running an older controller can archive only
        # the immediate turns around defeat. Before Civ restarts, recover a
        # recent measured boundary from the same launch's autosave rotation.
        latest = max(measured)
        launch = load(out/'launch-bootstrap.json')
        backup = out/f'recovery-autosaves-{time.time_ns()}'
        candidates = eligible(archive_autosave_window(saves,backup,
                              max(5,latest-5),latest,int(launch['time']*1_000_000_000)))
    require(candidates, 'No measured five-turn autosave preceded the interruption')
    receipt = max(candidates,key=lambda row:row['turn'])
    source = Path(receipt['archive']).resolve(strict=True)
    directory = out.resolve(strict=True)
    require(directory.parent==out.parent.resolve(strict=True) and source.is_relative_to(directory)
            and sha(source)==receipt['sha256'], 'Observer recovery autosave differs from its receipt')
    preferences = directory/'original-preferences.json'
    require(preferences.is_file(), 'Observer recovery needs the original preferences')
    cause='handoff' if stalled_handoff else 'observer'
    archive = directory.with_name(f'{directory.name}-interrupted-{cause}-{time.time_ns()}')
    save_name = f"interrupted-T{receipt['turn']}.Civ6Save"
    shutil.copyfile(source,directory/save_name)
    (directory/'interrupted-Lua.log').write_text(log,encoding='utf-8')
    directory.rename(archive)
    recovery = dict(save=str(archive/save_name),preferences=str(archive/preferences.name),
                    save_sha256=receipt['sha256'],surviving_observer=True)
    write_json(recovery_file,recovery)
    return recovery


def recovery_handoff(start, last_live):
    """Leave a full turn before defeat for switching the return seat.

    The last live sample can be in the middle of the turn that eliminates
    player zero. Autoplay needs that player alive through the *end* of a
    guarded interval. Use one guarded turn for any pending reload dialogue
    only when we have room, otherwise switch seats on the loaded boundary.
    """
    return start + 1 if last_live is not None and last_live > start + 1 else start


def finish(controller, start, end, out):
    """Keep every original AI autonomous until the final handoff and preserve the endpoint autosave."""
    controller.ready(start,'before-surviving-observer')
    # Civ needs a living human return seat when its finite autoplay expires.
    # Switch only the future handoff destination. No city, unit or research
    # orders are sent. The surviving seat receives control at the endpoint.
    activate = """
local function chooseReturnSeat(defeated)
    local best, size
    for _,p in ipairs(PlayerManager.GetAliveMajors()) do
        local id,n=p:GetID(),p:GetCities():GetCount()
        if id~=0 and id~=defeated and n>0 and
           (not best or n>size or (n==size and id<best)) then best,size=id,n end
    end
    assert(best)
    AutoplayManager.SetReturnAsPlayer(best)
    print('CSC_SURVIVING_RETURN_SEAT',Game.GetCurrentGameTurn(),best)
    return best
end
assert(not AutoplayManager.IsActive())
local returnSeat=chooseReturnSeat(-1)
Events.PlayerDefeat.Add(function(id)
    if id==returnSeat then returnSeat=chooseReturnSeat(id) end
end)
Automation.SetActive(false)
AutoplayManager.SetDisableAssertsForAutoplay(true)
AutoplayManager.SetTurns(__END__-Game.GetCurrentGameTurn())
AutoplayManager.SetObserveAsPlayer(-1)
AutoplayManager.SetActive(true)
"""
    try:
        controller.cmd(activate.replace('__END__',str(end)),'GameCore_Tuner','autoplay-to-surviving-seat',wait=2)
    except MissingAcknowledgment:
        proof=controller.state_read('verify-existing-survivor-operation')
        require(proof['active'] and proof['turn']+proof['remaining']==end,'Unconfirmed finite autoplay')
    last=start
    changed=time.monotonic()
    while time.monotonic()-changed < 600:
        row=controller.state_read('survivor-progress')
        turn=row['turn']
        if turn!=last:
            last,changed=turn,time.monotonic()
            write_json(out/'live-status.json',dict(row,target=end,endpoint=end,surviving_observer=True))
        if turn>=end:
            require(turn==end,'Continuous autoplay overran its endpoint')
            write_json(out/'surviving-endpoint.json',row)
            return
        # A different autoplay operation or an early handoff must be
        # investigated before issuing a new activation.
        if row['active']:
            require(turn+row['remaining'] in (end-1,end,end+1),'Continuous autoplay budget changed')
        time.sleep(2)
    raise RuntimeError(f'Continuous observer stalled at {last}; inspect live and popup records')
