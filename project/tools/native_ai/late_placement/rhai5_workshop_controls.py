"""Pin the subscribed RHAI5 package and replay the existing Lite policy.

The subscription is loaded directly by the game controller. Each seed gets
one opening for later treatment arms. The policy files must match the older
control exactly, but its game saves belong to a different mod identity.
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
import shortlist_pair
from surviving_observer import archive_for_recovery


SEEDS = (81226097, 51226097, 101226097)
SUBSCRIPTION = '3840533557'
MOD_ID = '7c2356d0-dec0-476d-9e7b-02d697dde6b2'


def pin(root, reference, workshop):
    """Freeze every Workshop file once. A Steam update needs a new decision."""
    identity, xml = package_identity(workshop)
    require(workshop.name == SUBSCRIPTION and identity == MOD_ID and
            'v5.222' in xml.findtext('Properties/Name'), 'Unexpected Workshop release')
    cfg = load(reference/'study.json')
    pins = cfg['pins']
    template = pins['seeds']['81226097']
    require((template['size'],template['speed'],template['endpoint']) == ('small','online',250),
            'Unexpected game format')
    pins['seeds'] = {str(seed):dict(template,game_seed=seed+1) for seed in SEEDS}
    pins['packages']['rhai5'] = dict(path=str(workshop), id=identity, version=xml.attrib['version'],
                                     name='RHAI5 v5.222 Beta', files=development_package_files(workshop))
    cfg.update(seeds=list(SEEDS), mods=['CSC','RHAI5 v5.222 Beta'],
               comparison='Workshop RHAI5 and original Lite, Small Online, separate shared starts')
    root.mkdir(parents=True,exist_ok=True)
    if (root/'study.json').exists():
        require(load(root/'study.json') == cfg, 'Workshop or benchmark inputs changed after pinning')
    else:
        shutil.copyfile(reference/'candidate.modinfo',root/'candidate.modinfo')
        write_json(root/'study.json',cfg)
    require(sha(root/'candidate.modinfo') == sha(reference/'candidate.modinfo'), 'Manifest drift')
    return pins


def play(root, reference, pins, manifest, seed):
    folder = root/str(seed)
    opening = folder/'opening'
    arm = folder/'control-lite-rhai5-t250'
    old = reference/'81226097/control-lite-rhai5-t250'
    control = load(old/'protocol.json')
    rh = pins['packages']['rhai5']
    install = Path(pins['packages']['csc']['path'])

    def preflight():
        require(not native_inventory(), 'Game controller in use')
        require(native_profile(Path(pins['binary'])) == (pins['executable_sha256'],pins['core_sha256']),
                'Civ binaries changed')
        require(development_package_files(Path(rh['path'])) == rh['files'], 'Workshop update detected')
        require(all(sha(install/name) == digest for name,digest in manifest.items()), 'CSC package drift')
        require(shutil.disk_usage(root).free > 8 * 1024**3, 'Review free disk space before launch')

    def verify_session(path):
        menu = load(path/'native-menu-configuration.json')
        require(menu['workshop_subscriptions'] == {MOD_ID:SUBSCRIPTION} and
                set(menu['enabled_mod_ids']) == {MOD_ID,pins['packages']['csc']['id']},
                'Expected CSC and the subscribed RHAI5 only')
        require(load(path/'session-closed.json')['verified'] and
                load(path/'preferences-restored.json')['verified'], 'Settings restoration incomplete')

    preflight()
    if not (opening/'checkpoint.json').is_file():
        print(seed, 'Creating new Workshop opening', flush=True)
        game.replay(root,seed,'prepare',1,rhai5=True)
    verify_session(opening)
    saved = load(opening/'checkpoint.json')
    require(sha(Path(saved['archive'])) == saved['sha256'] == sha(Path(saved['native_save'])),
            'Opening save changed')
    options = {key:control[key] for key in CONTROL_OPTIONS}
    options.update(rhai5=True, lite_reference=reference.parent/'csc-small-online-41226091/41226091/lite-t250/protocol.json',
                   replay_checkpoints=(75,100,125,150,175,200))
    recovery = folder/'resume-control.json'

    def resume():
        if not recovery.exists():
            archive_for_recovery(arm,recovery,Path(pins['saves']))
        return recovery_flags(load(recovery))

    def verify_policy():
        protocol = load(arm/'protocol.json')
        require(protocol['shared_save'] == saved['sha256'] and protocol['rhai5'] == MOD_ID,
                'Control used a different opening or package')
        for name,key in [('local-gameplay.lua','gameplay_sha256'),('vocabulary-connectors.sql','active_sha256')]:
            require(sha(arm/name) == control[key] == protocol[key], 'Control policy changed')

    original_launch = game.launch

    def checked_launch(profile, out):
        verify_policy()
        return original_launch(profile,out)

    if not (arm/'measured.json').exists():
        print(seed, 'Replaying original Lite on Workshop RHAI5', flush=True)
        extra = resume() if recovery.exists() or (arm/'observer-eliminated.json').exists() else {}
        game.launch = checked_launch
        try:
            preflight()
            try:
                game.replay(root,seed,'native',250,label=arm.name,**options,**extra)
            except ObserverEliminated:
                if extra:
                    raise
                extra = resume()
                preflight()
                game.replay(root,seed,'native',250,label=arm.name,**options,**extra)
        finally:
            game.launch = original_launch
    verify_policy()
    verify_session(arm)
    preflight()
    require('RH_DistrictPlanner.lua OK - loaded' in read(arm/'Lua.log'), 'Missing planner startup')
    print(seed, 'Verified control and restored settings', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('reference',type=Path)
    p.add_argument('workshop',type=Path)
    p.add_argument('--seed',type=int,choices=SEEDS,action='append')
    p.add_argument('--pin-only',action='store_true')
    args = p.parse_args()
    inputs = pin(args.root,args.reference,args.workshop)
    print('Pinned',SUBSCRIPTION,len(inputs['packages']['rhai5']['files']),'files',flush=True)
    if not args.pin_only:
        game.NativeSession = shortlist_pair.NativeSession = ReplaySession
        qualified = load(args.reference.parent/'csc-service-proxies-20261128/qualification-package.json')
        for number in args.seed or SEEDS:
            play(args.root,args.reference,inputs,qualified,number)
