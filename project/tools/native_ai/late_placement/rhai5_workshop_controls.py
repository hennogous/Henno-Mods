"""Pin the subscribed RHAI5 package and replay controls or named Lite trials.

The subscription is loaded directly by the game controller. Each seed gets
one opening for its treatment arms. Controls preserve the archived policy
files exactly. The older Workshop version has a different save identity.
"""
import argparse
from pathlib import Path
import shutil

from driver import load, native_inventory, read, require, sha, write_json
from economy_factorial import development_package_files, native_profile, package_identity
from full_game_controller.controller import ObserverEliminated
from large_guidance_benchmark import recovery_flags
import lightweight_guidance as game
from rhai5_layout_replay import CONTROL_OPTIONS
from rhai5_saved_building_replay import ReplaySession
from rhai5_workshop_profile import LOCAL_SELLER_TRIALS, TRIALS
import shortlist_pair
from surviving_observer import archive_for_recovery


SEEDS = (81226097, 51226097, 101226097)
HOLDOUTS = (121226103, 121226109)
SUBSCRIPTION = '3840533557'
MOD_ID = '7c2356d0-dec0-476d-9e7b-02d697dde6b2'


def pin(root, reference, workshop, *, holdouts=False):
    """Freeze every Workshop file once. A Steam update needs a new decision."""
    identity, xml = package_identity(workshop)
    require(workshop.name == SUBSCRIPTION and identity == MOD_ID and
            'v5.222' in xml.findtext('Properties/Name'), 'Unexpected Workshop release')
    cfg = load(reference/'study.json')
    pins = cfg['pins']
    template = pins['seeds']['81226097']
    require((template['size'],template['speed'],template['endpoint']) == ('small','online',250),
            'Unexpected game format')
    # Never add fresh seeds to a frozen historical study. A separate
    # study directory protects all earlier opening and policy identities.
    seeds = HOLDOUTS if holdouts else SEEDS
    pins['seeds'] = {str(seed):dict(template,game_seed=seed+1) for seed in seeds}
    pins['packages']['rhai5'] = dict(path=str(workshop), id=identity, version=xml.attrib['version'],
                                     name='RHAI5 v5.222 Beta', files=development_package_files(workshop))
    cfg.update(seeds=list(seeds), mods=['CSC','RHAI5 v5.222 Beta'],
               comparison='Workshop RHAI5 and original Lite, Small Online, separate shared starts')
    root.mkdir(parents=True,exist_ok=True)
    if (root/'study.json').exists():
        require(load(root/'study.json') == cfg, 'Workshop or benchmark inputs changed after pinning')
    else:
        shutil.copyfile(reference/'candidate.modinfo',root/'candidate.modinfo')
        write_json(root/'study.json',cfg)
    require(sha(root/'candidate.modinfo') == sha(reference/'candidate.modinfo'), 'Manifest drift')
    return pins


def select_holdout_release(root, measured, release):
    """Lock one measured release across both fresh maps before starting either."""
    from lite_release import frozen_payload
    study=load(root/'study.json')
    require(study['seeds']==list(HOLDOUTS) and release.isalnum(),
            'Choose a named release for the registered holdout study')
    protocol=load(measured/'protocol.json')
    require(protocol['seed'] in SEEDS and protocol['mode']=='native' and protocol['turn']==250
            and protocol.get('lite_release') and (measured/'measured.json').is_file()
            and all(load(measured/p)['verified'] for p in ('preferences-restored.json','session-closed.json')),
            'Select a completed development release')
    old=load(measured.parent.parent/'study.json')['pins']
    require(all(study['pins'][k]==old[k] for k in ('core_sha256','executable_sha256'))
            and study['pins']['packages']['csc']==old['packages']['csc'],'Base game or CSC package differs')
    original=(root/'candidate.modinfo').read_bytes()
    require((measured.parent.parent/'candidate.modinfo').read_bytes()==original,'Base CSC manifest differs')
    selection=dict(release=release,files=protocol['lite_release'])
    record=root/'holdout-release.json'
    if record.exists():
        require(load(record)==selection,'The holdout study already selected another release')
    else:
        require(not any(root.glob('*/opening/checkpoint.json')) and
                not any((root/'standalone-lite').glob('*/opening/checkpoint.json')),
                'Select the candidate before generating holdout openings')
    # One physical destination for every selection prevents concurrent
    # launchers from qualifying different winners in this study.
    frozen_payload(root/'release-selected',original,selection['files'],measured_files=measured/'lite-release')
    if not record.exists():
        write_json(record,selection)


def check_release_queue(root, arm, release, endpoint):
    """Retire expensive follow-up games at the boundary between controller sessions.

    An operator can add a line to the study's paused-releases.txt while a batch
    runs. A new process reads it before staging a T250 game. Keep completed
    comparisons available, allow short diagnostics, and leave the current game
    and its cleanup entirely in the owning controller's hands. Exit nonzero so
    callers cannot mistake a skipped game for a measured endpoint.
    """
    pause = root/'paused-releases.txt'
    if not release or endpoint != 250 or (arm/'measured.json').is_file() or not pause.is_file():
        return
    if release in {line.strip() for line in pause.read_text(encoding='utf-8-sig').splitlines()}:
        print('Paused before launch:', arm, flush=True)
        raise SystemExit(75)


def play(root, reference, pins, manifest, seed, *, standalone=False, trial=None,
         release=None, control_arm=None, endpoint=250):
    # Short opening diagnostics still start from the verified T1 save.
    # Keep their receipts separate from T250 qualification and holdouts.
    require(endpoint==250 or (endpoint in (25,75) and seed in SEEDS and release
            and not standalone and not trial), 'Expected a pinned Workshop opening diagnostic')
    # Standalone and Workshop use identical Lite policy bytes. Their saves,
    # seat checks, menu selections and controller recovery records must never
    # cross the mod boundary, even when their nominal map seed is the same.
    common_root = root
    if standalone:
        cfg = load(root/'study.json')
        cfg.update(mods=['CSC'], comparison='Standalone Lite with its own opening')
        directory = root/'standalone-lite'
        directory.mkdir(exist_ok=True)
        if (directory/'study.json').exists():
            require(load(directory/'study.json')==cfg and
                    sha(directory/'candidate.modinfo')==sha(root/'candidate.modinfo'),
                    'Standalone study changed')
        else:
            shutil.copyfile(root/'candidate.modinfo',directory/'candidate.modinfo')
            write_json(directory/'study.json',cfg)
        root = directory
    folder = root/str(seed)
    opening = folder/'opening'
    arm = folder/('standalone-lite-t250' if standalone else 'control-lite-rhai5-t250')
    if release:
        require(not trial and release.isalnum(), 'Use a release label without a separate trial')
        # Some standalone controls predate this directory. Use those
        # exact, verified openings. Do not create a nominally similar one.
        selected=seed in HOLDOUTS and (common_root/'holdout-release.json').is_file()
        if selected:
            # Stock and Full are the holdout controls. One opening per mod
            # stack suffices; playing a retired Lite build adds no comparator.
            selection=load(common_root/'holdout-release.json')
            require(control_arm is None and selection['release']==release and
                    load(common_root/'release-selected'/'identity.json')['files']==selection['files'],
                    'Run the preselected holdout release')
        else:
            control_arm = control_arm or arm
            require((control_arm/'measured.json').is_file(), 'Finish the matching Lite control first')
            control_protocol=load(control_arm/'protocol.json')
            require(control_protocol['seed']==seed and control_protocol['mode']=='native' and
                    control_protocol['turn']==250 and control_protocol.get('rhai5')==(None if standalone else MOD_ID),
                    'Control must use the matching seed, endpoint and mod stack')
            previous = control_arm.parent/'opening'
            if not opening.exists() and previous.is_dir():
                folder.mkdir(exist_ok=True)
                shutil.copytree(previous,opening)
            require((opening/'checkpoint.json').exists() and
                    load(opening/'checkpoint.json')['sha256'] == control_protocol['shared_save'],
                    'Release needs the matching control opening')
        # Report readers key on the directory name, even across stacks.
        stack = 'standalone' if standalone else 'workshop'
        arm = folder/f'lite-{stack}-{release}-t{endpoint}'
        check_release_queue(common_root, arm, release, endpoint)
    if trial:
        require(trial in TRIALS and (not standalone or trial=='shared'),
                'Only shared repairs can run in standalone Lite')
        require((arm/'measured.json').is_file(), 'Finish the matching control first')
        arm = folder/f'lite-{trial}-t250'
    old = reference/('standalone-lite/81226097/standalone-lite-t250' if standalone
                     else '81226097/control-lite-rhai5-t250')
    rh = pins['packages']['rhai5']
    install = Path(pins['packages']['csc']['path'])

    def preflight():
        require(not native_inventory(), 'Game controller in use')
        require(native_profile(Path(pins['binary'])) == (pins['executable_sha256'],pins['core_sha256']),
                'Civ binaries changed')
        if not standalone:
            require(development_package_files(Path(rh['path'])) == rh['files'], 'Workshop update detected')
        require(all(sha(install/name) == digest for name,digest in manifest.items()), 'CSC package drift')
        require(shutil.disk_usage(root).free > 8 * 1024**3, 'Review free disk space before launch')

    def verify_session(path):
        menu = load(path/'native-menu-configuration.json')
        expected = {} if standalone else {MOD_ID:SUBSCRIPTION}
        require(menu.get('workshop_subscriptions',{})==expected and
                set(menu['enabled_mod_ids'])=={pins['packages']['csc']['id'],*expected},
                'Unexpected mod set in the game controller')
        require(load(path/'session-closed.json')['verified'] and
                load(path/'preferences-restored.json')['verified'], 'Settings restoration incomplete')

    preflight()
    if not (opening/'checkpoint.json').is_file():
        print(seed, 'Creating opening for', arm.name, flush=True)
        game.replay(root,seed,'prepare',1,rhai5=not standalone)
    verify_session(opening)
    saved = load(opening/'checkpoint.json')
    require(sha(Path(saved['archive'])) == saved['sha256'] == sha(Path(saved['native_save'])),
            'Opening save changed')
    if release:
        # A diagnostic provides two separately pinned test overlays. The
        # ordinary T250 series continues using the ModBuddy release files.
        # Cover early investment and endgame recovery with the same
        # 25-turn replay windows as the middle game. The T64 Dam in
        # Tenochtitlan consumed a shared supplier before the old T75
        # checkpoint. These are copies of ordinary autosaves.
        options = dict(lite_release=True, lite_release_pin=common_root/('release-selected' if selected else f'release-{release}'),
                       rhai5=not standalone, replay_checkpoints=tuple(range(25,250,25)) if endpoint==250 else ())
    else:
        control = load(old/'protocol.json')
        options = {key:control[key] for key in CONTROL_OPTIONS}
        options.update(rhai5=not standalone, lite_reference=old/'protocol.json', replay_archived_lite=True,
                       replay_checkpoints=() if standalone else (75,100,125,150,175,200))
        if trial:
            options.update(replay_archived_lite=False,workshop_trial=trial)
            if trial!='shared':
                options['ready_producer_value']=LOCAL_SELLER_TRIALS.get(trial,12)
    variant = release or trial
    if endpoint!=250:
        variant=f'{variant}-t{endpoint}'
    recovery = folder/(f'resume-{variant}-trial.json' if variant else 'resume-control.json')

    def resume():
        if not recovery.exists():
            archive_for_recovery(arm,recovery,Path(pins['saves']))
        return recovery_flags(load(recovery))

    def verify_policy():
        protocol = load(arm/'protocol.json')
        require(protocol['turn']==endpoint and protocol['shared_save'] == saved['sha256'] and
                protocol.get('rhai5') == (None if standalone else MOD_ID),
                'Control used a different opening or package')
        require(protocol.get('workshop_trial')==trial, 'Different policy recorded for this arm')
        if release:
            identity=protocol['lite_release']
            require(identity and all(sha(arm/'lite-release'/name)==digest for name,digest in identity.items()),
                    'Staged Lite release changed')
            # Share this pin across all seeds and both mod stacks.
            pin_file = common_root/f'release-{release}.json'
            if not pin_file.exists():
                write_json(pin_file,identity)
            require(load(pin_file)==identity, 'New Lite files need a new release label')
            return
        for name,key in [('local-gameplay.lua','gameplay_sha256'),('vocabulary-connectors.sql','active_sha256')]:
            require(sha(arm/name)==protocol[key] and (trial or protocol[key]==control[key]),
                    'Staged policy changed')
        if trial:
            # Preserve exact composed bytes across new seeds and recoveries.
            identity = {key:protocol[key] for key in ('gameplay_sha256','active_sha256')}
            pin_file = root/f'trial-{trial}.json'
            if not pin_file.exists():
                write_json(pin_file,identity)
            require(load(pin_file)==identity, 'Trial changed between seeds')

    original_launch = game.launch

    def checked_launch(profile, out):
        verify_policy()
        return original_launch(profile,out)

    if not (arm/'measured.json').exists():
        print(seed, 'Replaying', arm.name, flush=True)
        extra = resume() if recovery.exists() or (arm/'observer-eliminated.json').exists() else {}
        game.launch = checked_launch
        try:
            preflight()
            try:
                game.replay(root,seed,'native',endpoint,label=arm.name,**options,**extra)
            except ObserverEliminated:
                if extra:
                    raise
                extra = resume()
                preflight()
                game.replay(root,seed,'native',endpoint,label=arm.name,**options,**extra)
            except RuntimeError as error:
                # A hidden presentation on the first tick after the
                # observer returns can survive a reload of that same turn.
                # Retry once, from the preceding measured autosave. Keep
                # the original logs and leave other failures for review.
                if extra or str(error)!='Native ten-minute turn stall':
                    raise
                preflight()
                archive_for_recovery(arm,recovery,Path(pins['saves']),stalled_handoff=True)
                game.replay(root,seed,'native',endpoint,label=arm.name,**options,**resume())
        finally:
            game.launch = original_launch
    verify_policy()
    verify_session(arm)
    preflight()
    require(('RH_DistrictPlanner.lua OK - loaded' in read(arm/'Lua.log')) == (not standalone),
            'Unexpected Workshop planner startup state')
    print(seed, 'Verified', arm.name, 'and restored settings', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('reference',type=Path)
    p.add_argument('workshop',type=Path)
    p.add_argument('--seed',type=int,choices=SEEDS+HOLDOUTS,action='append')
    p.add_argument('--holdouts',action='store_true',help='Use a separate study for the preregistered fresh seeds')
    p.add_argument('--release',help='Benchmark a named version of the main mod Lite actions')
    p.add_argument('--opening-end',type=int,choices=(25,75),
                   help='Stop a named Workshop diagnostic at the first census or turn 75')
    p.add_argument('--control-arm',type=Path,help='Existing matching control outside this study, single seed only')
    p.add_argument('--select-from',type=Path,help='Freeze this measured release for both unopened holdout maps')
    p.add_argument('--pin-only',action='store_true')
    p.add_argument('--standalone',action='store_true',help='Separate CSC-only opening and pinned Lite control')
    p.add_argument('--trial',choices=TRIALS,help='Replay a treatment against this exact control opening')
    args = p.parse_args()
    require(not args.opening_end or (args.release and args.seed and not any(
        (args.holdouts,args.trial,args.standalone,args.pin_only,args.control_arm))),
        'Opening windows need an explicit development seed and a Workshop release')
    seeds = HOLDOUTS if args.holdouts else SEEDS
    require(all(seed in seeds for seed in args.seed or []) and
            (not args.control_arm or (len(args.seed or [])==1 and args.release)),
            'Use the matching study and one seed per external control')
    inputs = pin(args.root,args.reference,args.workshop,holdouts=args.holdouts)
    if args.select_from:
        require(args.holdouts and args.release and not args.control_arm and not args.trial,
                'Select a named measured release for holdout games')
        select_holdout_release(args.root,args.select_from,args.release)
    print('Pinned',SUBSCRIPTION,len(inputs['packages']['rhai5']['files']),'files',flush=True)
    if not args.pin_only:
        game.NativeSession = shortlist_pair.NativeSession = ReplaySession
        qualified = load(args.reference.parent/'csc-service-proxies-20261128/qualification-package.json')
        for number in args.seed or seeds:
            play(args.root,args.reference,inputs,qualified,number,standalone=args.standalone,
                 trial=args.trial,release=args.release,control_arm=args.control_arm,endpoint=args.opening_end or 250)
