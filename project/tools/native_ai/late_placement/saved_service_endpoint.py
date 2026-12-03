"""Read operating Service links from a benchmark endpoint whose last UI sample was early."""
import argparse
import re
import time
from pathlib import Path
from types import SimpleNamespace

from driver import (HERE, HeldProcess, NativeSession, launch, load, lua, make_probe_controller,
                    native_inventory, read, require, restore_preferences, sha, write_json)
from ce_replay import DLL, verify_modules
from economy_factorial import select_stack
from later_stage_results import SERVICE_END, SERVICE_LINK
from mature_guidance_replay import replace


def inspect(root, reference, arm):
    """Recreate the measured build, load the fingerprinted save, and never issue a game turn."""
    study = load(root/'study.json')
    seed, = study['seeds']
    folder = root/str(seed)/arm
    pins = study['pins']
    protocol = load(folder/'protocol.json')
    endpoint = protocol['turn']
    measured = load(folder/'measured.json')
    require(measured['last_ui_clock'] <= endpoint and not native_inventory(), 'Game unavailable')
    if (folder/'endpoint-autosave.json').exists():
        checkpoint = load(folder/'endpoint-autosave.json')
        save, digest = Path(checkpoint['native_save']), checkpoint['receipt']['sha256']
    else:
        checkpoint = load(folder/'checkpoint.json')
        save, digest = Path(checkpoint['native_save']), checkpoint['sha256']
    require(sha(save) == digest, 'Saved endpoint changed')
    out = folder/'endpoint-readback'
    if out.exists():
        require(load(out/'session-closed.json')['verified'], 'Previous endpoint readback has not closed')
        out = folder/f'endpoint-readback-{time.time_ns()}'
    out.mkdir()
    user = Path(pins['userdata'])
    package = Path(pins['packages']['csc']['path'])
    qualified = load(reference/'qualification-package.json')
    require(all(sha(package/name) == value for name,value in qualified.items()),'CSC build changed')
    mode = protocol['mode']
    require(mode in ('native','advanced'), 'Readback expects a qualified Lite or Full save')
    staged = []
    controller = make_probe_controller(out,user_root=user)
    session = NativeSession(out,controller,inventory=native_inventory,hold=HeldProcess,write=write_json)
    seats = load(folder/'source.json')['original_ai']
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
        for context in ('GameCore_Tuner','CSC_AI_BakersGameplay','PlotInfo'):
            session.wait_context(context,600)
        fork = Path(pins['packages']['ce']['path'])/'Binaries/Win64'/DLL if mode=='advanced' else None
        verify_modules(session,fork,out,pins['core_sha256'])
        clock = f"assert(Game.GetCurrentGameTurn()=={endpoint});print('CSC_ENDPOINT_CLOCK_OK')"
        require('CSC_ENDPOINT_CLOCK_OK' in controller.cmd(clock,'GameCore_Tuner','verify-save-clock'),'Wrong Core turn')
        # A saved Core boundary may load before UI state finishes catching up.
        # Wait on the UI clock with read-only probes and keep its last proven
        # turn if it never reaches the exact endpoint.
        deadline = time.monotonic()+120
        while True:
            ui = controller.cmd("print('CSC_SAVED_ENDPOINT_UI_TURN', Game.GetCurrentGameTurn())",
                                'PlotInfo','verify-save-ui-clock')
            turns = re.findall(r'CSC_SAVED_ENDPOINT_UI_TURN\s+(\d+)',ui)
            require(len(turns)==1, 'No UI turn proof after load')
            ui_turn = int(turns[0])
            if ui_turn==endpoint:
                break
            if ui_turn>endpoint or time.monotonic()>=deadline:
                write_json(out/'endpoint-ui-unavailable.json',dict(core_turn=endpoint,ui_turn=ui_turn))
                raise RuntimeError(f'UI stayed at turn {ui_turn} for Core turn {endpoint}')
            time.sleep(5)
        code = (f'assert(Game.GetCurrentGameTurn()=={endpoint})\n'
                +'local CSC_MILESTONE_SERVICE_EVERY_TURN=false\nlocal CSC_MILESTONE_SERVICE_PLAYERS='
                +lua({i:True for i in seats})+'\n'+read(HERE/'later_stage_service_watch.lua'))
        raw = controller.cmd(code,'PlotInfo','read-exact-final-services')
        (out/'services.txt').write_text(raw,encoding='utf-8')
        end, = SERVICE_END.findall(raw)
        rows = SERVICE_LINK.findall(raw)
        links = sorted(set(rows))
        require(int(end[0])==endpoint and int(end[1])==len(rows)==len(links) and
                all(int(r[0])==endpoint and int(r[1]) in seats for r in links), 'Incomplete endpoint links')
        require('CSC_ENDPOINT_CLOCK_OK' in controller.cmd(clock,'GameCore_Tuner','verify-unchanged-clock'),
                'Game advanced during readback')
        result = dict(turn=endpoint,save_sha256=digest,links=links,unresolved=int(end[2]))
    finally:
        try:
            if session.owner is not None and session.owner.poll() is None:
                session.close(restore_preferences=lambda:restore_preferences(controller,out)
                              if (out/'original-preferences.json').is_file() else None,menu_timeout=600)
        finally:
            if staged and not native_inventory():
                for dest,expected,original in reversed(staged):
                    require(sha(dest)==expected,'Installed input changed during readback')
                    replace(dest,original)
    require(session.closed,'Endpoint inspection still owns the game')
    write_json(folder/'saved-service-endpoint.json', result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('reference',type=Path)
    parser.add_argument('arm')
    inspect(**vars(parser.parse_args()))
