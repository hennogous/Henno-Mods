"""Run a pinned standalone CSC comparison through the game controller.

Each Lite release shares the native opening with stock. Full uses the same
map and roster in its own CE-enabled start. The controller checks opening
identity, enabled mods, endpoints, settings and the native process lifetime.
"""
from argparse import ArgumentParser
from pathlib import Path
import shutil

from driver import load, native_inventory, require, sha
from economy_factorial import development_package_files, native_profile
from full_game_controller.controller import ObserverEliminated
from large_guidance_benchmark import recovery_flags
from lightweight_guidance import replay
from lite_full_comparison import verify_session
from lite_release import frozen_payload
from lite_supplier_choice import check_policy
from surviving_observer import archive_for_recovery


def run(root, seeds, arms):
    config = load(root/'study.json')
    pins = config['pins']
    packages = pins['packages']
    installed = Path(packages['csc']['path'])
    manifest = (root/'candidate.modinfo').read_bytes()

    def preflight(ce):
        require(not (root/'PAUSE').exists() and not native_inventory(), 'Game in use or paused')
        require(shutil.disk_usage(root).free > 12*1024**3, 'Review disk usage')
        require(native_profile(Path(pins['binary'])) == (pins['executable_sha256'],pins['core_sha256']),
                'Civ version changed')
        require(development_package_files(installed) == packages['csc']['files'], 'CSC package changed')
        if ce:
            require(development_package_files(Path(packages['ce']['path'])) == packages['ce']['files'],
                    'CE package changed')

    for seed in seeds:
        require(seed in config['seeds'], 'Unregistered seed')
        folder = root/str(seed)
        folder.mkdir(exist_ok=True)
        for arm in ['opening',*arms]:
            require(arm in ('opening','stock','full') or arm in config['profiles'], 'Use a pinned arm')
            ce = arm=='full'
            ids = [packages['csc']['id']]
            if ce:
                ids.append(packages['ce']['id'])
            start = folder/('prepare-advanced' if ce else 'opening')
            if not (start/'checkpoint.json').exists():
                preflight(ce)
                replay(root,seed,'prepare-advanced' if ce else 'prepare',1,rhai5=False)
            verify_session(start,ids)
            header = load(start/'checkpoint.json')
            require(header['turn']==1 and sha(start/'opening.Civ6Save')==header['sha256']
                    and sha(Path(header['native_save']))==header['sha256'], 'Opening changed')
            if arm=='opening':
                continue
            require(load(start/'source.json')==load(folder/'opening/source.json'), 'Map or seats changed')
            options = {}
            if ce:
                mode,label = 'advanced','full-t250'
                options.update(ce_opening=True,as_installed=True,deposit_cues=True)
            elif arm=='stock':
                mode,label = 'stock','stock-t250'
            else:
                mode,label = 'native',f'lite-standalone-{arm}-t250'
                release = root/('release-'+arm)
                frozen_payload(release,manifest,config['profiles'][arm])
                options.update(lite_release=True,lite_release_pin=release,
                               replay_checkpoints=tuple(range(25,250,25)))
            output = folder/label
            if not (output/'measured.json').is_file():
                preflight(ce)
                resume = folder/(label+'-recovery.json')
                extra = recovery_flags(load(resume)) if resume.exists() else {}
                print('Starting',seed,arm,flush=True)
                try:
                    replay(root,seed,mode,250,label=label,rhai5=False,**options,**extra)
                except (ObserverEliminated,RuntimeError) as error:
                    stalled = str(error)=='Native ten-minute turn stall'
                    if extra or not (stalled or isinstance(error,ObserverEliminated)):
                        raise
                    preflight(ce)
                    archive_for_recovery(output,resume,Path(pins['saves']),stalled_handoff=stalled)
                    replay(root,seed,mode,250,label=label,rhai5=False,
                           **options,**recovery_flags(load(resume)))
            verify_session(output,ids)
            protocol = load(output/'protocol.json')
            require(protocol['seed']==seed and protocol['turn']==250 and not protocol.get('rhai5')
                    and protocol['mode']==mode and protocol['shared_save']==header['sha256']
                    and load(output/'source.json')==load(start/'source.json'), 'Wrong benchmark arm')
            if mode=='native':
                require(protocol['lite_release']==config['profiles'][arm], 'Wrong Lite package')
                log = (output/'Lua.log').read_text(encoding='utf-8-sig',errors='replace')
                check_policy(log)
                require('CSC_LITE_UNLOCK_FAULT' not in log,'Research callback failed')
            preflight(ce)
            print('Verified',seed,arm,flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--seeds',type=int,nargs='+',required=True)
    parser.add_argument('--arms',nargs='+',required=True)
    run(**vars(parser.parse_args()))
