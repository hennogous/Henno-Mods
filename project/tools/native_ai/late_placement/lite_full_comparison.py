"""Fill missing stock and Full controls alongside a measured standalone Lite game."""
import argparse
from pathlib import Path
import shutil

from driver import load, native_inventory, require, sha, write_json
from economy_factorial import development_package_files, native_profile
from full_game_controller.controller import ObserverEliminated
from large_guidance_benchmark import benchmark_results, recovery_flags
from lightweight_guidance import replay
from surviving_observer import archive_for_recovery


def verify_session(folder, ids):
    menu=load(folder/'native-menu-configuration.json')
    require(menu['verified'] and set(menu['enabled_mod_ids'])==set(ids), 'Unexpected enabled mod set')
    require(all(load(folder/name)['verified'] for name in ('session-closed.json','preferences-restored.json')),
            'Game or settings restoration incomplete')


def run(lite, full_reference, qualification):
    root=lite.parent.parent
    pins=load(root/'study.json')['pins']
    reference_pins=load(full_reference.parent.parent/'study.json')['pins']
    source=load(lite/'protocol.json')
    seed=source['seed']
    packages=pins['packages']
    csc,ce=packages['csc'],packages['ce']
    require(source['mode']=='native' and not source.get('rhai5') and source['turn']==250
            and (lite/'measured.json').is_file(), 'Use a measured standalone Lite game')
    verify_session(lite,[csc['id']])
    verify_session(full_reference,[csc['id'],ce['id']])
    require(all(pins[k]==reference_pins[k] for k in ('core_sha256','executable_sha256'))
            and all(packages[k]==reference_pins['packages'][k] for k in ('csc','ce')),
            'CSC, CE or Civ version differs from the original Full comparator')
    manifest=load(qualification)
    installed=Path(csc['path'])
    require(manifest.get('Civ Supply Chains.modinfo')==load(full_reference/'installed-guidance.json')['manifest'],
            'Use the same qualified CSC package as the Full benchmark')

    def preflight():
        require(not native_inventory() and shutil.disk_usage(root).free>8*1024**3,
                'Game controller occupied or insufficient disk space')
        require(native_profile(Path(pins['binary']))==(pins['executable_sha256'],pins['core_sha256'])
                and development_package_files(Path(ce['path']))==ce['files'], 'Civ or CE changed')
        require(all(sha(installed/name)==digest for name,digest in manifest.items()),
                'Installed CSC differs from the qualified package')

    # The original seed already has both controls. Other seeds reuse the
    # Lite opening for stock and verify a separately generated CE opening.
    reuse=load(full_reference/'protocol.json')['seed']==seed
    folder=full_reference.parent if reuse else lite.parent
    for mode,label in [('stock','stock-t250'),('prepare-advanced','prepare-advanced'),('advanced','full-t250')]:
        arm=folder/label
        priming=mode=='prepare-advanced'
        receipt=arm/('checkpoint.json' if priming else 'measured.json')
        if not receipt.is_file():
            require(not reuse,'Historical comparison arm missing')
            preflight()
            options=dict(ce_opening=True,as_installed=True,deposit_cues=True,full_reference=full_reference) if mode=='advanced' else {}
            recovery=folder/(label+'-comparison-recovery.json')
            def resume():
                if not recovery.exists():
                    archive_for_recovery(arm,recovery,Path(pins['saves']))
                return recovery_flags(load(recovery))
            extra=resume() if recovery.exists() or (arm/'observer-eliminated.json').exists() else {}
            try:
                replay(root,seed,mode,1 if priming else 250,label=label,**options,**extra)
            except ObserverEliminated:
                if priming or extra:
                    raise
                extra=resume()
                preflight()
                replay(root,seed,mode,250,label=label,**options,**extra)
        verify_session(arm,[csc['id']] if mode=='stock' else [csc['id'],ce['id']])
        require(load(arm/'source.json')==load(lite/'source.json'), 'Map, leaders or starting plots differ')
    require(load(folder/'stock-t250/protocol.json')['shared_save']==source['shared_save'],
            'Stock and Lite must use the exact same opening save')
    result=benchmark_results([folder/'stock-t250',lite,folder/'full-t250'])
    write_json(lite/'stock-lite-full.json',result)
    return result['targets']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('lite','full_reference','qualification'):
        parser.add_argument(name,type=Path)
    print(run(**vars(parser.parse_args())))
