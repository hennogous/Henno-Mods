"""Finish a matched game whose original spectator dies during ordinary autoplay."""
import time

from driver import require, write_json
from full_game_controller.transport import MissingAcknowledgment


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
