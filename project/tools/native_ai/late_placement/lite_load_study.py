"""Matched CSC load study. Run from a frozen install with the game controller.

Each case owns one Civ process. Stage only the two Lite sources or the
guidance-off manifest. Restore original files before the next case. Never
attach to a game that was already running. A stock opening save is shared
by both modes of a given stack, independently of other mod combinations.
"""
from argparse import ArgumentParser
from datetime import datetime
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
from types import SimpleNamespace
import xml.etree.ElementTree as ET

from driver import (HeldProcess, NativeSession, launch, load, make_probe_controller,
                    native_inventory, read, require, restore_preferences, sha, write_json)
from ce_bakers_fresh import untuned_manifest
from economy_factorial import (development_package_files, host_roster, native_profile,
                               read_opening, select_stack)
from full_game_controller.checkpoint import save_inactive_boundary
from mature_guidance_replay import replace
from rhai5_delivery import CSC, LUA, MANIFEST, SQL

CL = '95b955fc-2dd1-41c5-989e-0265d98a28bd'


@lru_cache(maxsize=64)
def digest(path, stamp=None):
    # Each worker hashes the collection before first use. Later launches
    # reuse a digest only with an unchanged file list, sizes and timestamps.
    files = development_package_files(path)
    return hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()


def pin_collection(root, stacks, folders):
    """Freeze extra content separately so the CSC-only pilot stays reproducible."""
    config = load(root/'study.json')
    enabled = set().union(*stacks.values()) - {CSC}
    packages = {}
    for identity in sorted(enabled):
        manifest = folders[identity]
        require(ET.parse(manifest).getroot().get('id').lower()==identity, 'Wrong mod '+identity)
        packages[identity] = dict(path=str(manifest.parent), name=manifest.stem,
                                  digest=digest(manifest.parent))
    for key in set(stacks) & set(config['stacks']):
        require(stacks[key]==config['stacks'][key], 'Cannot redefine a pinned stack')
    require(not (root/'collection.json').exists(), 'Collection already pinned')
    write_json(root/'collection.json',dict(stacks=stacks,packages=packages))


def content(root,config,stack):
    """Fail before launch if Steam or a local build has changed a test input."""
    if stack=='csc':
        return config['stacks'][stack], []
    collection = load(root/'collection.json')
    enabled = collection['stacks'][stack]
    subscriptions = []
    for identity in enabled:
        if identity==CSC:
            continue
        package = collection['packages'][identity]
        folder = Path(package['path'])
        stamp = tuple(sorted((str(f),s.st_size,s.st_mtime_ns) for f in folder.rglob('*')
                             if f.is_file() for s in (f.stat(),)))
        require(digest(folder,stamp)==package['digest'], 'Changed package '+package['name'])
        if folder.name.isdecimal():
            subscriptions.append(dict(id=identity,path=str(folder)))
    return enabled, subscriptions


def guidance_off(data):
    tree = ET.fromstring(data)
    require(tree.attrib['id'] == CSC, 'Wrong mod')
    actions = tree.find('InGameActions')
    lite = [node for node in actions if node.get('id', '').startswith('CSC_Lite_')]
    require({node.findtext('File') for node in lite} >= {LUA, SQL}, 'Expected main Lite build')
    for node in lite:
        actions.remove(node)
    # Older pinned builds also registered the CE publisher. Keep their strict
    # manifest check, while the shipping control only needs the connector removed.
    if actions.find("*[@id='CSC_AI_BakersGameplay']") is not None:
        return untuned_manifest(tree)
    connector, = actions.findall("UpdateDatabase[@id='CSC_AI_Connectors']")
    require([f.text for f in connector.findall('File')] == ['Data/CSC_Q_ALL_AI_Connectors.sql'],
            'Refuse to strip unrelated gameplay from the control')
    actions.remove(connector)
    return ET.tostring(tree, encoding='utf-8', xml_declaration=True)


def pin(root, settings, source):
    """Snapshot all replaceable inputs, including the player's exact originals."""
    require(not native_inventory() and not (root/'study.json').exists(), 'Active game or existing study')
    mod = Path(settings['mod'])
    settings['installed'] = development_package_files(mod)
    settings['executables'] = list(native_profile(Path(settings['binary'])))
    for name in (LUA, SQL, MANIFEST):
        path = root/'original'/name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(mod/name, path)
    for name in (LUA, SQL):
        path = root/'lite'/name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source/name, path)
    (root/'off').mkdir()
    (root/'off'/MANIFEST).write_bytes(guidance_off((mod/MANIFEST).read_bytes()))
    settings['overlays'] = {k: development_package_files(root/k) for k in ('off','lite')}
    write_json(root/'study.json', settings)


def catalogue(user, out, mode):
    """Cross-check SQL, gameplay Lua and the definition counts from GameEffects."""
    for name in ('GameEffects.log','LoadGameViewState.log','Modding.log','Lua.log','Database.log'):
        p = user/'Logs'/name
        if p.is_file():
            shutil.copyfile(p, out/name)
    log = (out/'Lua.log').read_text(encoding='utf-8-sig',errors='replace')
    db = sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro', uri=True)
    try:
        counts = {table:db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]
                  for table in ('Requirements','RequirementSets','RequirementSetRequirements',
                                'Modifiers','Districts','Features','Improvements','Terrains')}
        counts['ai'] = db.execute("SELECT COUNT(*) FROM Requirements WHERE RequirementId GLOB 'CSC_AI_*' OR RequirementId GLOB 'CSC_AL_*'").fetchone()[0]
        if mode in ('lite','original'):
            if mode == 'lite':
                counts['codes'] = db.execute('SELECT COUNT(*) FROM CSC_AI_LiteGateCodes').fetchone()[0]
                require(counts['codes'], 'Missing shared switch dictionary')
            counts['signals'] = db.execute('SELECT COUNT(*) FROM CSC_AI_ServiceResearch').fetchone()[0]
            require(counts['signals'] and 'CSC_LITE_STANDALONE_START' in log,
                    'Incomplete Lite load')
        else:
            require(not counts['ai'] and 'CSC_LITE_STANDALONE_START' not in log, 'Guidance leaked into control')
        write_json(out/'catalogue.json', counts)
        require('CSC_LOCAL_CUE_FAULT' not in log and 'Runtime Error:' not in log, 'Check Lua.log')
        return counts
    finally:
        db.close()


def play(controller,out,endpoint,seats,saves):
    """Same read-only observations and popup recovery as the standalone series."""
    from lightweight_guidance import observers, keep_endpoint_autosave
    from full_game_controller.checkpoint import (SaveFileUnavailable, SavePermissionUnavailable,
                                                 archive_autosave_window)
    controller.study_endpoint = endpoint
    controller.observer_warning_senders = seats
    controller.autoplay_interval_seconds = 2700
    controller.allow_observer_warning_dismissal = controller.allow_observer_first_meet_dismissal = True
    controller.allow_observer_congress_review = controller.allow_one_more_turn = True
    observers(controller,seats,context='CSC_AdjacencyGameplay')
    launched = int(load(out/'launch-bootstrap.json')['time']*1e9)
    for turn in range(5,endpoint+1,5):
        controller.play(turn)
        if turn-5 in (50,100,150,175,200,225):
            folder = out/'replays'
            saved, = archive_autosave_window(saves,folder,turn-5,turn-5,launched)
            write_json(folder/f'receipt-{turn-5}.json',saved)
        if turn%25==0:
            print('Observed',out.name,turn,flush=True)
    try:
        checkpoint = save_inactive_boundary(controller,turn=endpoint,name='CSC_'+out.name,
                                            native_directory=saves,archive=out/'endpoint.Civ6Save')
        write_json(out/'checkpoint.json',checkpoint)
    except (SaveFileUnavailable,SavePermissionUnavailable) as error:
        keep_endpoint_autosave(out,saves,endpoint,str(error))


def run(root, stack, mode, kind, label, *, endpoint=1):
    config = load(root/'study.json')
    seed, game = config['seed'], config['game']
    mod, binary, user, saves = (Path(config[k]) for k in ('mod','binary','userdata','saves'))
    enabled, subscriptions = content(root,config,stack)
    require(CSC in enabled and mode in ('off','lite','original') and kind in ('fresh','save'), 'Unknown case')
    require(endpoint==1 or (endpoint>=25 and endpoint%25==0 and kind=='save' and mode!='off'),
            'Gameplay compares the installed and revised Lite from one save')
    require(label.isalnum() and not (root/'PAUSE').exists(), 'Invalid label or paused')
    out = root/(stack+'-'+label+'-'+mode+'-'+kind)
    reference = root/(stack+'-opening.json')
    if kind == 'save':
        checkpoint = load(reference)
        require(checkpoint['verified'] and checkpoint['turn']==1, 'Opening save missing')
    require(not native_inventory() and shutil.disk_usage(root).free > 12*1024**3, 'Check game or disk space')
    require(list(native_profile(binary)) == config['executables'], 'Binary changed')
    require(development_package_files(mod) == config['installed'], 'User build changed')
    overlay = {} if mode=='original' else config['overlays'][mode]
    if overlay:
        require(development_package_files(root/mode) == overlay, 'Overlay changed')
    out.mkdir()
    write_json(out/'protocol.json', dict(seed=seed, stack=stack, enabled=enabled, mode=mode, kind=kind,
        endpoint=endpoint,turn=endpoint,opening=checkpoint['sha256'] if kind=='save' else None))
    controller = make_probe_controller(out,user_root=user)
    session = NativeSession(out,controller,inventory=native_inventory,hold=HeldProcess,write=write_json)
    changed = {}

    def restore():
        for path, (original, staged) in changed.items():
            require(path.read_bytes()==staged, 'Preserve changed file '+str(path))
            replace(path,original)
        require(development_package_files(mod)==config['installed'], 'Check CSC restoration')
        write_json(out/'package-restored.json', dict(verified=True))

    print('Starting',out.name,flush=True)
    try:
        # Both gameplay arms enable the same built-in publication log. The
        # load-only pairs use the shipped quiet mode. No scoring edits here.
        trace = Path(LUA)
        paths = [Path(name) for name in overlay]
        if endpoint>1 and trace not in paths:
            paths.append(trace)
        for name in paths:
            original, staged = (root/'original'/name).read_bytes(), (root/mode/name).read_bytes()
            if endpoint>1 and name==trace:
                marker = b'local traceLite = false'
                require(staged.count(marker)==1,'Unknown diagnostic switch')
                staged = staged.replace(marker,b'local traceLite = true')
                (out/'traced.lua').write_bytes(staged)
                write_json(out/'trace.json',dict(source=sha(root/mode/name),active=sha(out/'traced.lua')))
            path = mod/name
            require(path.read_bytes()==original and not native_inventory(), 'Game or package changed')
            replace(path,staged)
            changed[path] = original, staged
        session.start(lambda: launch(SimpleNamespace(binary=binary),out))
        session.wait_context('MainMenu',180)
        select_stack(session,out,enabled,workshop=subscriptions)
        def eligible():
            return read_opening(controller,out,game['roster'],csc=True,cl=CL in enabled,ce=False)
        contexts = ('GameCore_Tuner','PlotInfo') + (('CSC_AdjacencyGameplay',) if endpoint>1 else ())
        if kind == 'fresh':
            session.issue_once('host-load-study',host_roster(seed,game),'MainMenu')
            session.ready_after_issue(1,contexts,eligibility=eligible,timeout=1500)
        else:
            session.load_once(checkpoint['native_save'],sha256=checkpoint['sha256'],native_directory=saves,
                              turn=1,contexts=contexts,eligibility=eligible,timeout=1500)
        timing = load(out/'session-source-ready.json')['loading']
        print('Ready',out.name,timing,flush=True)
        counts = catalogue(user,out,mode)
        print('Catalogue',counts,flush=True)
        if reference.exists():
            require(load(reference)['world']==load(out/'source.json'), 'Map or seats changed')
        elif kind=='fresh' and mode=='off':
            checkpoint = save_inactive_boundary(controller,turn=1,name=f'CSC_Load_{seed}_{stack}',
                                                native_directory=saves,archive=out/'opening.Civ6Save')
            write_json(reference,dict(checkpoint,world=load(out/'source.json')))
        if endpoint>1:
            play(controller,out,endpoint,load(out/'source.json')['original_ai'],saves)
            if mode=='lite' and (out/'checkpoint.json').exists():
                from customer_gate_preview import inspect_shared
                inspect_shared(controller,out,endpoint,read(root/mode/LUA))
    finally:
        if session.owner is not None and session.owner.poll() is None:
            session.close(restore_preferences=lambda: restore_preferences(controller,out)
                          if (out/'original-preferences.json').is_file() else None,
                          restore_package=restore, menu_timeout=360)
        elif not native_inventory():
            restore()
        if endpoint>1 and session.closed:
            shutil.copyfile(user/'Logs/Lua.log',out/'Lua.log')
            for name in ('AI_CityBuild.csv','City_BuildQueue.csv','AI_Research.csv'):
                if (user/'Logs'/name).is_file():
                    shutil.copyfile(user/'Logs'/name,out/name)
    require(session.closed and load(out/'preferences-restored.json')['verified'], 'Check normal closure')
    print('Restored',out.name,flush=True)
    if endpoint>1:
        from ai_lite_harvest_records import archive
        from lightweight_guidance import summarize_finished
        from later_stage_results import service_durations
        from service_proxy_results import base_loss_cohort
        archive(out,user/'Logs',load(out/'source.json')['original_ai'])
        summarize_finished(out,endpoint,False,False,True)
        write_json(out/'services.json',service_durations(read(out/'Lua.log'),2,endpoint))
        write_json(out/'supply.json',base_loss_cohort(out))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('cases',nargs='+',help='stack:mode:fresh|save:label')
    parser.add_argument('--through',type=int,default=1)
    parser.add_argument('--last-start',type=datetime.fromisoformat,
                        help='Local deadline to begin another case. Leave time for loading and restoration.')
    args = parser.parse_args()
    for case in args.cases:
        if args.last_start and datetime.now()>=args.last_start:
            print('Stopped before',case,'at launch cutoff',flush=True)
            break
        run(args.root,*case.split(':'),endpoint=args.through)
