"""Read an exact saved Service endpoint or follow it with the same native policy."""
import argparse
import re
import shutil
import time
from pathlib import Path
from types import SimpleNamespace

from driver import (HERE, HeldProcess, NativeSession, launch, load, lua, make_probe_controller,
                    native_inventory, read, require, restore_preferences, sha, write_json)
from ce_replay import DLL, verify_modules
from economy_factorial import select_stack
from full_game_controller.checkpoint import SaveFileUnavailable, SavePermissionUnavailable, save_inactive_boundary
from lightweight_guidance import keep_endpoint_autosave
from later_stage_results import SERVICE_END, SERVICE_LINK
from mature_guidance_replay import replace


class EndpointUIUnavailable(RuntimeError):
    """The saved Core endpoint exists while the UI still shows another turn."""


def read_services(controller, out, seats, turn, save_digest, *, allow_ui_lag=False):
    clock = f"assert(Game.GetCurrentGameTurn()=={turn});print('CSC_ENDPOINT_CLOCK_OK')"
    require('CSC_ENDPOINT_CLOCK_OK' in controller.cmd(clock, 'GameCore_Tuner', 'verify-save-clock'),
            'Wrong Core turn')
    # A saved Core boundary may load before UI state finishes catching up.
    deadline = time.monotonic() + 120
    while True:
        ui = controller.cmd("print('CSC_SAVED_ENDPOINT_UI_TURN', Game.GetCurrentGameTurn())",
                            'PlotInfo','verify-save-ui-clock')
        turns = re.findall(r'CSC_SAVED_ENDPOINT_UI_TURN\s+(\d+)', ui)
        require(len(turns) == 1, 'No UI turn proof after load')
        ui_turn = int(turns[0])
        if ui_turn == turn:
            break
        if ui_turn > turn or time.monotonic() >= deadline:
            write_json(out/f'endpoint-ui-unavailable-{turn}.json', dict(core_turn=turn, ui_turn=ui_turn))
            message = f'UI stayed at turn {ui_turn} for Core turn {turn}'
            if allow_ui_lag:
                # The verified Core save can drive autoplay. Keep its missing
                # UI count explicit, including when it is the source boundary.
                return dict(turn=turn, save_sha256=save_digest, ui_unavailable=message)
            raise EndpointUIUnavailable(message)
        time.sleep(5)
    code = (f'assert(Game.GetCurrentGameTurn()=={turn})\n'
            +'local CSC_MILESTONE_SERVICE_EVERY_TURN=false\nlocal CSC_MILESTONE_SERVICE_PLAYERS='
            +lua({i:True for i in seats})+'\n'+read(HERE/'later_stage_service_watch.lua'))
    raw = controller.cmd(code,'PlotInfo',f'read-exact-services-{turn}')
    (out/f'services-{turn}.txt').write_text(raw,encoding='utf-8')
    end, = SERVICE_END.findall(raw)
    rows = SERVICE_LINK.findall(raw)
    links = sorted(set(rows))
    require(int(end[0])==turn and int(end[1])==len(rows)==len(links) and
            all(int(row[0])==turn and int(row[1]) in seats for row in links), 'Incomplete endpoint links')
    require('CSC_ENDPOINT_CLOCK_OK' in controller.cmd(clock,'GameCore_Tuner','verify-unchanged-clock'),
            'Game advanced during readback')
    return dict(turn=turn,save_sha256=save_digest,links=links,unresolved=int(end[2]))


def inspect(root, reference, arm, through=None):
    """Load a fingerprinted save and stage the recorded policy bytes unchanged."""
    study = load(root/'study.json')
    seed, = study['seeds']
    folder = root/str(seed)/arm
    pins = study['pins']
    protocol = load(folder/'protocol.json')
    endpoint = protocol['turn']
    measured = load(folder/'measured.json')
    require(measured['last_ui_clock'] <= endpoint and not native_inventory(), 'Game unavailable')
    require(through is None or (endpoint < through and endpoint % 5 == through % 5 == 0),
            'Follow-through requires later five-turn controller boundaries')
    if (folder/'endpoint-autosave.json').exists():
        checkpoint = load(folder/'endpoint-autosave.json')
        save, digest = Path(checkpoint['native_save']), checkpoint['receipt']['sha256']
    else:
        checkpoint = load(folder/'checkpoint.json')
        save, digest = Path(checkpoint['native_save']), checkpoint['sha256']
    require(sha(save) == digest, 'Saved endpoint changed')
    out = folder/('endpoint-readback' if through is None else f'follow-through-t{through}')
    if out.exists():
        if through is not None:
            require(not (out/'follow-through.json').exists(), 'Follow-through already recorded')
        # Preserve evidence from earlier attempts, including failed launches.
        out = out.with_name(f'{out.name}-{time.time_ns()}')
    out.mkdir()
    user = Path(pins['userdata'])
    package = Path(pins['packages']['csc']['path'])
    qualified = load(reference/'qualification-package.json')
    require(all(sha(package/name) == value for name,value in qualified.items()),'CSC build changed')
    mode = protocol['mode']
    require(mode in ('native','advanced'), 'Readback expects a qualified Lite or Full save')
    staged = []
    controller = make_probe_controller(out,user_root=user)
    controller.study_endpoint = through or endpoint
    controller.observer_warning_senders = range(1, len(pins['seeds'][str(seed)]['roster']))
    controller.autoplay_interval_seconds = 2700
    controller.allow_observer_warning_dismissal = controller.allow_observer_first_meet_dismissal = True
    controller.allow_observer_congress_review = controller.allow_one_more_turn = True
    session = NativeSession(out,controller,inventory=native_inventory,hold=HeldProcess,write=write_json)
    seats = load(folder/'source.json')['original_ai']

    def restore_staged():
        # A restore can run after normal exit or a partial startup. Accept a
        # file already restored by this callback, and reject unrelated edits.
        for dest,expected,original in reversed(staged):
            if dest.read_bytes() != original:
                require(sha(dest) == expected, 'Installed input changed during readback')
                replace(dest, original)

    def keep_logs():
        for name in ('Lua.log','AI_CityBuild.csv','City_BuildQueue.csv'):
            log=user/'Logs'/name
            if log.is_file():
                shutil.copyfile(log,out/name)

    try:
        if mode == 'native':
            for name,artifact,key in [
                ('Data/CSC_Q_ALL_AI_Connectors.sql','vocabulary-connectors.sql','active_sha256'),
                ('Lua_UI/AI/CSC_AI_BakersGameplay.lua','local-gameplay.lua','gameplay_sha256')]:
                source = folder/artifact
                dest = package/name
                require(sha(source) == protocol[key], 'Archived Lite treatment differs')
                original = dest.read_bytes()
                replace(dest,source.read_bytes())
                staged.append((dest,protocol[key],original))
        session.start(lambda:launch(SimpleNamespace(binary=Path(pins['binary'])),out))
        session.wait_context('MainMenu')
        enabled = ['csc','ce'] if mode=='advanced' else ['csc']
        select_stack(session,out,[pins['packages'][key]['id'] for key in enabled])
        session.issue_load_once(save,sha256=digest,native_directory=Path(pins['saves']),turn=endpoint)
        contexts = ('GameCore_Tuner', 'CSC_AI_BakersGameplay', 'PlotInfo')
        if through is None:
            for context in contexts:
                session.wait_context(context, 600)
        else:
            # The controller must start from the settled checkpoint clock.
            # A successful LoadGame transmission alone leaves it at turn 1.
            session.ready_after_issue(endpoint, contexts, eligibility=lambda: sha(save) == digest, timeout=600)
        fork = Path(pins['packages']['ce']['path'])/'Binaries/Win64'/DLL if mode=='advanced' else None
        verify_modules(session,fork,out,pins['core_sha256'])
        result = read_services(controller, out, seats, endpoint, digest, allow_ui_lag=through is not None)
        if through is not None:
            # At the held endpoint, register evidence collection before
            # continuing with stock autoplay. Keep this segment out of the
            # original matched timing and Service sample windows.
            watch = ('local CSC_MILESTONE_SERVICE_EVERY_TURN=true\n'
                     +'local CSC_MILESTONE_INCLUDE_HANDOFFS=true\nlocal CSC_MILESTONE_SERVICE_PLAYERS='
                     +lua({i:True for i in seats})+'\n'+read(HERE/'later_stage_service_watch.lua'))
            raw = controller.cmd(watch,'PlotInfo','observe-follow-through-services')
            require('CSC_MILESTONE_SERVICE_INSTALLED' in raw, 'Service follow-through observer did not register')
            for turn in range(endpoint + 5, through + 1, 5):
                controller.play(turn)
            saves = Path(pins['saves'])
            try:
                final = save_inactive_boundary(controller, turn=through, name=f'CSC_FOLLOW_{seed}_T{through}',
                                               native_directory=saves, archive=out/'endpoint.Civ6Save')
                write_json(out/'checkpoint.json', final)
                final_digest = final['sha256']
            except (SaveFileUnavailable, SavePermissionUnavailable) as error:
                keep_endpoint_autosave(out, saves, through, str(error))
                final_digest = load(out/'endpoint-autosave.json')['receipt']['sha256']
            final_readback = read_services(controller, out, seats, through, final_digest, allow_ui_lag=True)
    finally:
        try:
            if session.owner is not None and session.owner.poll() is None:
                session.close(restore_preferences=lambda:restore_preferences(controller,out)
                              if (out/'original-preferences.json').is_file() else None,
                              restore_package=restore_staged,after_native_exit=keep_logs,menu_timeout=600)
        finally:
            if staged and not native_inventory():
                restore_staged()
    require(session.closed,'Endpoint inspection still owns the game')
    if 'links' in result:
        write_json(folder/'saved-service-endpoint.json', result)
    if through is not None:
        require('CSC_MILESTONE_SERVICE_FAULT' not in read(out/'Lua.log'), 'Service follow-through observer faulted')
        write_json(out/'follow-through.json', dict(source=result, endpoint=final_readback))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('reference',type=Path)
    parser.add_argument('arm')
    parser.add_argument('--through',type=int,help='Continue the exact saved policy to this later five-turn boundary')
    inspect(**vars(parser.parse_args()))
