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
from economy_factorial import development_package_files, rhai5_stack_options, select_stack
from full_game_controller.checkpoint import SaveFileUnavailable, SavePermissionUnavailable, save_inactive_boundary
from lightweight_guidance import (append_scoped_trial, keep_endpoint_autosave, operating_supply_guard_sql,
                                  responsive_reviews_source, supply_guard_source, weighted_supplier_yield_sql)
from later_stage_results import SERVICE_END, SERVICE_LINK
from mature_guidance_replay import replace


class EndpointUIUnavailable(RuntimeError):
    """The saved Core endpoint exists while the UI still shows another turn."""


def stage_stavanger_trial(folder, out, stavanger_penalty=1):
    sql = (folder/'vocabulary-connectors.sql').read_bytes()
    gameplay = (folder/'local-gameplay.lua').read_bytes()
    # The installed study package may already include a Lite module. Use the
    # main-entry boundary inside the fingerprinted replay itself, preserving
    # all of the archived control bytes outside the appended fixture.
    entry = b'-- Main CSC tuning entry point for Bakers and Tailors.'
    boundary = b'\nend\n'+entry
    require(gameplay.count(boundary) == 1, 'Expected one archived CSC gameplay boundary')
    main_gameplay = gameplay.split(boundary, 1)[1]
    sql, gameplay = append_scoped_trial(out, sql, gameplay, entry+main_gameplay, 'stavanger_campus_guard')
    if stavanger_penalty == 4:
        # A larger raw amount prorates onto partial matches. Keep the
        # verified one-unit shape and raise its separate yield price instead.
        sql += weighted_supplier_yield_sql('YIELD_CSC_AI_STAVANGER_SUPPLIER')+b"""
UPDATE ModifierArguments SET Value = 'YIELD_CSC_AI_STAVANGER_SUPPLIER'
WHERE ModifierId = 'CSC_AI_TRIAL_STAVANGER_RICE' AND Name = 'YieldType';
"""
        (out/'vocabulary-connectors.sql').write_bytes(sql)
    return sql, gameplay


def stage_operating_guard_trial(folder, out, protocol):
    # Replay the same city without naming it in policy. Replace the archived
    # city review and guard with their standard candidate variants. Those
    # are the same inputs that a subsequent fresh comparison runs.
    coalesced = protocol.get('coalesce_growth_reviews', False)
    overlays = (
        (supply_guard_source(True), supply_guard_source(True, operating_supply_guard=True)),
        (responsive_reviews_source(coalesced), responsive_reviews_source(coalesced, True)),
    )
    gameplay = (folder/'local-gameplay.lua').read_bytes()
    for ordinary, trial in overlays:
        require(gameplay.count(ordinary.encode()) == 1, 'Expected one archived city review and supplier guard')
        gameplay = gameplay.replace(ordinary.encode(), trial.encode(), 1)
    sql = (folder/'vocabulary-connectors.sql').read_bytes()+operating_supply_guard_sql()
    (out/'vocabulary-connectors.sql').write_bytes(sql)
    (out/'local-gameplay.lua').write_bytes(gameplay)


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


def inspect(root, reference, arm, through=None, survey_stavanger_campus=False, protect_stavanger_rice=False,
            stavanger_penalty=1, operating_guard=False, seed=None):
    """Load a fingerprinted save with its recorded policy and any named trial."""
    study = load(root/'study.json')
    # Multi-seed campaigns reuse arm names. Never choose an arbitrary
    # opening or let an out-of-study folder supply another game's endpoint.
    if seed is None:
        require(len(study['seeds'])==1,'Choose --seed for a multi-seed study')
        seed, = study['seeds']
    require(seed in study['seeds'],'Endpoint seed is outside this study')
    folder = root/str(seed)/arm
    pins = study['pins']
    protocol = load(folder/'protocol.json')
    require(protocol['seed']==seed,'Endpoint protocol belongs to another seed')
    endpoint = protocol['turn']
    measured = load(folder/'measured.json')
    require(measured['last_ui_clock'] <= endpoint and not native_inventory(), 'Game unavailable')
    require(through is None or (endpoint < through and endpoint % 5 == through % 5 == 0),
            'Follow-through requires later five-turn controller boundaries')
    require(not protect_stavanger_rice or survey_stavanger_campus, 'The Rice trial requires the Campus survey')
    require(stavanger_penalty == 1 or (stavanger_penalty == 4 and protect_stavanger_rice),
            'The larger penalty belongs to the matched Stavanger trial')
    require(not operating_guard or (survey_stavanger_campus and not protect_stavanger_rice),
            'Compare the reusable guard without the fixed site rules')
    survey_end = 250 if protect_stavanger_rice else 190
    require(not survey_stavanger_campus or (seed==31226089 and arm=='lite-stirling-service-site-t175'
                                          and endpoint==175 and through==survey_end),
            f'The Campus site survey needs the matched turn-175 checkpoint through turn {survey_end}')
    if (folder/'endpoint-autosave.json').exists():
        checkpoint = load(folder/'endpoint-autosave.json')
        save, digest = Path(checkpoint['native_save']), checkpoint['receipt']['sha256']
    else:
        checkpoint = load(folder/'checkpoint.json')
        save, digest = Path(checkpoint['native_save']), checkpoint['sha256']
    require(sha(save) == digest, 'Saved endpoint changed')
    if protect_stavanger_rice or operating_guard:
        control = folder/'follow-through-t190'
        require(load(control/'session-closed.json')['verified']
                and load(control/'follow-through.json')['source']['save_sha256'] == digest,
                'The Campus control used a different save')
    label = 'endpoint-readback' if through is None else f'follow-through-t{through}'
    if stavanger_penalty == 4:
        label += '-rice-penalty-4'
    if operating_guard:
        label += '-operating-guard-native-family'
    out = folder/label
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
    require(not survey_stavanger_campus or mode == 'native', 'The Campus trial needs native-only Lite')
    enabled = ['csc','ce'] if mode=='advanced' else ['csc']
    if protocol.get('rhai5'):
        # A saved active effect depends on the loaded mod stack. Use the
        # same RHAI5 package and normal controller subscription handling.
        package_pin = pins['packages']['rhai5']
        require(protocol['rhai5']==package_pin['id'] and
                development_package_files(Path(package_pin['path']))==package_pin['files'],
                'The saved RHAI5 package differs from the benchmark pin')
        enabled.append('rhai5')
    native_files = (
        ('Data/CSC_Q_ALL_AI_Connectors.sql','vocabulary-connectors.sql','active_sha256'),
        ('Lua_UI/AI/CSC_AI_BakersGameplay.lua','local-gameplay.lua','gameplay_sha256'),
    )
    if mode == 'native':
        require(all(sha(folder/artifact) == protocol[key] for _, artifact, key in native_files),
                'Archived Lite treatment differs')
    if protect_stavanger_rice:
        # Stage an archived control plus one isolated rule. The game loads the
        # rule before replay and the controller restores the installed build.
        stage_stavanger_trial(folder, out, stavanger_penalty)
    if operating_guard:
        stage_operating_guard_trial(folder, out, protocol)
    staged = []
    controller = make_probe_controller(out,user_root=user)
    controller.study_endpoint = through or endpoint
    controller.observer_warning_senders = range(1, len(pins['seeds'][str(seed)]['roster']))
    controller.autoplay_interval_seconds = 2700
    controller.allow_observer_warning_dismissal = controller.allow_observer_first_meet_dismissal = True
    controller.allow_observer_congress_review = controller.allow_one_more_turn = True
    session = NativeSession(out,controller,inventory=native_inventory,hold=HeldProcess,write=write_json)
    seats = load(folder/'source.json')['original_ai']
    stop_reason = None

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
            for name, artifact, _ in native_files:
                source = (out if protect_stavanger_rice or operating_guard else folder)/artifact
                dest = package/name
                original = dest.read_bytes()
                replace(dest,source.read_bytes())
                staged.append((dest,sha(source),original))
        session.start(lambda:launch(SimpleNamespace(binary=Path(pins['binary'])),out))
        session.wait_context('MainMenu')
        select_stack(session,out,[pins['packages'][key]['id'] for key in enabled],
                     **rhai5_stack_options(pins,enabled))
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
        if protect_stavanger_rice:
            require('CSC_STAVANGER_CAMPUS_RICE_GUARD_READY' in read(user/'Logs/Lua.log'),
                    'Campus Rice guard did not register in gameplay')
        if operating_guard:
            require(re.search(r'CSC_LITE_OPERATING_SUPPLY_READY\s+[1-9]\d*',read(user/'Logs/Lua.log')),
                    'Operating Service guard did not register in gameplay')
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
            if survey_stavanger_campus:
                # This earlier saved replay matches the qualified census and
                # all logged production through turn 174. Keep the archived
                # policy, adding just the legal-site readback around the bid.
                modules = ('city_material_cue_sites.lua', 'observe_supply_district_sites.lua',
                           'observe_supplier_reservations.lua')
                survey = ('do\nlocal diagnosticSeed=31226089\nlocal diagnosticStavangerCampus=true\n'
                          +'\n'.join(read(HERE/name) for name in modules)+'\nend')
                raw = controller.cmd(survey, 'PlotInfo', 'observe-stavanger-campus')
                require('CSC_SUPPLIER_RESERVATIONS_READY' in raw, 'Campus site observer did not register')
            observed_through = through
            for turn in range(endpoint + 5, through + 1, 5):
                controller.play(turn)
                if survey_stavanger_campus and turn in (180,185):
                    controller.cmd('CSC_OBSERVE_SUPPLIER_RESERVATIONS()', 'PlotInfo', f'campus-handoff-{turn}')
                if stavanger_penalty == 4 and turn == 190:
                    # Once the destructive tile already has the Campus, the
                    # strength test is settled. Preserve that boundary. A
                    # reroute or a later bid keeps the planned Service window.
                    log = read(user/'Logs/Lua.log')
                    sites = set(re.findall(r'CSC_STAVANGER_CAMPUS_ACTUAL\s+\d+\s+(\d+)',log))
                    if sites == {'1461'}:
                        stop_reason = 'campus_founded_on_rice'
                        observed_through = turn
                        break
            saves = Path(pins['saves'])
            try:
                final = save_inactive_boundary(controller, turn=observed_through, name=f'CSC_FOLLOW_{seed}_T{observed_through}',
                                               native_directory=saves, archive=out/'endpoint.Civ6Save')
                write_json(out/'checkpoint.json', final)
                final_digest = final['sha256']
            except (SaveFileUnavailable, SavePermissionUnavailable) as error:
                keep_endpoint_autosave(out, saves, observed_through, str(error))
                final_digest = load(out/'endpoint-autosave.json')['receipt']['sha256']
            final_readback = read_services(controller, out, seats, observed_through, final_digest, allow_ui_lag=True)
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
        log = read(out/'Lua.log')
        require('CSC_MILESTONE_SERVICE_FAULT' not in log, 'Service follow-through observer faulted')
        if survey_stavanger_campus:
            observed = {int(turn) for turn in re.findall(r'CSC_STAVANGER_CAMPUS_CITY\s+(\d+)', log)}
            require(set(range(181,188)) <= observed, 'Campus survey is missing turns around reservation')
        if protect_stavanger_rice:
            guard = {int(turn):int(value) for turn,value in re.findall(r'CSC_STAVANGER_CAMPUS_RICE_GUARD\s+(\d+)\s+(\d+)',log)}
            require(set(range(180,188)) <= guard.keys(), 'Campus trial is missing guard readings')
        response = dict(source=result, endpoint=final_readback)
        if protect_stavanger_rice or operating_guard:
            response['policy_trial'] = {artifact: sha(out/artifact) for _, artifact, _ in native_files}
        if protect_stavanger_rice:
            response['raw_private_penalty'] = 1
            response['relative_private_yield_weight'] = stavanger_penalty
        if stop_reason:
            response['stop_reason'] = stop_reason
        write_json(out/'follow-through.json', response)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('reference',type=Path)
    parser.add_argument('arm')
    parser.add_argument('--seed',type=int,help='Opening to inspect when several seeds use this arm name')
    parser.add_argument('--through',type=int,help='Continue the exact saved policy to this later five-turn boundary')
    parser.add_argument('--survey-stavanger-campus', action='store_true',
                        help='Read legal Campus alternatives and the active supplier guard in the matched turn-175 save')
    parser.add_argument('--protect-stavanger-rice', action='store_true',
                        help='Add the city-local Campus guard to the audited checkpoint and follow it to turn 250')
    parser.add_argument('--stavanger-penalty', type=int, choices=(1,4), default=1,
                        help='Price the same Rice deduction at this multiple of the ordinary private yield')
    parser.add_argument('--operating-guard', action='store_true',
                        help='Use the reusable Service supplier policy in the matched turn-175 Campus survey')
    inspect(**vars(parser.parse_args()))
