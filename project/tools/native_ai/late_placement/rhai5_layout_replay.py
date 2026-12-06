"""Replay an archived Lite + RHAI5 opening with one of the capped placement policies."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil

import lightweight_guidance as game
from driver import load, native_inventory, require, sha, write_json
from economy_factorial import development_package_files, native_profile
from full_game_controller.controller import ObserverEliminated
from large_guidance_benchmark import benchmark_results, recovery_flags
from surviving_observer import archive_for_recovery


CONTROL_OPTIONS = (
    'deposit_cues', 'layout_floor', 'frontier', 'release_ambiguous_floor', 'vocabulary',
    'service_guidance', 'chain_opportunities', 'supply_guard', 'customer_standing',
    'operating_customer', 'responsive_reviews', 'city_buildings', 'producer_value',
    'cue_cache', 'ready_buyer_value', 'customer_guard_threshold', 'service_customer_pattern',
    'neighboring_service_quarters', 'customer_clue_limit', 'weighted_customer_sites',
)


def expected_inputs(control, protocol, established, second_building=False):
    """Derive the two treatment files from the exact policy that played this opening."""
    for filename, key in [('local-gameplay.lua','gameplay_sha256'), ('vocabulary-connectors.sql','active_sha256')]:
        require(sha(control/filename)==protocol[key], f'Archived control changed: {filename}')
    script = (control/'local-gameplay.lua').read_bytes()
    sites, vocabulary, survey = game.rhai5_material_cluster_modules(established)
    for ordinary, treatment in (
        (game.city_sites_source(False),sites),
        (game.vocabulary_source(True),vocabulary),
        (game.supply_guard_source(True),game.supply_guard_source(True,rhai5_early_supply_guard=True)+'\n'+survey),
    ):
        require(script.count(ordinary.encode())==1, 'Expected one pinned control module')
        script = script.replace(ordinary.encode(),treatment.encode(),1)
    sql = (control/'vocabulary-connectors.sql').read_bytes()+game.ready_producer_sql(12)
    if second_building:
        primary = game.read(game.HERE/'ai_lite_city_building_value.lua').encode()
        secondary = game.read(game.HERE/'ai_lite_rhai5_second_building.lua').encode()
        require(script.count(primary)==1, 'Expected one pinned city building selector')
        script = script.replace(primary, primary+b'\n'+secondary, 1)
    return {'local-gameplay.lua':sha256(script).hexdigest(),
            'vocabulary-connectors.sql':sha256(sql).hexdigest()}


def run(control, lite_reference, package_manifest, through, established_customer, verify_only, second_building=False):
    root = control.parent.parent
    data = load(control/'protocol.json')
    seed = data['seed']
    pins = load(root/'study.json')['pins']
    settings = pins['seeds'][str(seed)]
    require(data['mode']=='native' and data['rhai5']==pins['packages']['rhai5']['id']
            and (settings['size'],settings['speed'],data['turn'])==('small','online',250),
            'Choose the Small Online native Lite + RHAI5 control')
    checkpoint = load(control.parent/'opening'/'checkpoint.json')
    require(checkpoint['verified'] and checkpoint['turn']==1 and
            data['shared_save']==checkpoint['sha256']==sha(Path(checkpoint['archive'])), 'Opening save changed')
    require(load(control/'source.json')==load(control.parent/'opening'/'source.json'), 'Opening seats or map changed')
    expected = expected_inputs(control,data,established_customer,second_building)
    options = {key:data[key] for key in CONTROL_OPTIONS}
    options.update(lite_reference=lite_reference,rhai5=True,neutral_quarter_cues=True,
                   ready_producer_value=12,rhai5_material_cluster_cue=True,rhai5_early_supply_guard=True,
                   rhai5_established_customer=established_customer,rhai5_second_building=second_building)
    profile = 'established-customer' if established_customer else 'material-cluster'
    if second_building:
        profile += '-second-building'
    arm = control.parent/f'lite-rhai5-{profile}-t{through}'
    print(seed,profile,through,expected,flush=True)
    if verify_only:
        return

    require(not native_inventory() and (control/'measured.json').is_file() and
            load(control/'preferences-restored.json')['verified'],
            'Finish and close the control before starting the matched treatment')
    require(native_profile(Path(pins['binary']))==(pins['executable_sha256'],pins['core_sha256']),
            'Civ binaries changed')
    package = pins['packages']['rhai5']
    require(development_package_files(Path(package['path']))==package['files'], 'RHAI5 package changed')
    csc = Path(pins['packages']['csc']['path'])
    require(all(sha(csc/name)==digest for name,digest in load(package_manifest).items()), 'CSC package changed')

    # The control may have been removed from the Load menu. Restore only its
    # fingerprinted opening and leave every other named save alone.
    slot = Path(checkpoint['native_save'])
    require(slot.parent.resolve()==Path(pins['saves']).resolve(), 'Opening slot lies outside the recorded save folder')
    if not slot.exists():
        shutil.copyfile(checkpoint['archive'],slot)
    require(sha(slot)==data['shared_save'], 'The native opening slot contains a different save')
    recovery = root/f'{arm.name}-recovery.json'

    def run_arm(**extra):
        game.replay(root,seed,'native',through,label=arm.name,**options,**extra)

    def recover():
        if not recovery.exists():
            archive_for_recovery(arm,recovery,Path(pins['saves']))
        run_arm(**recovery_flags(load(recovery)))

    if not (arm/'measured.json').is_file():
        if recovery.exists() or (arm/'observer-eliminated.json').exists():
            recover()
        else:
            try:
                run_arm()
            except ObserverEliminated:
                recover()
    require(load(arm/'session-closed.json')['verified'] and load(arm/'protocol.json')['shared_save']==data['shared_save']
            and all(sha(arm/name)==digest for name,digest in expected.items()), 'Treatment identity or restoration differs')
    write_json(root/f'{arm.name}-comparison.json',benchmark_results([control,arm],through=through))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    parser.add_argument('lite_reference',type=Path,help='Reference Lite protocol used when the control was generated')
    parser.add_argument('package_manifest',type=Path,help='Pinned qualification-package.json')
    parser.add_argument('--through',type=int,choices=(75,125,150,250),default=250)
    parser.add_argument('--established-customer',action='store_true')
    parser.add_argument('--second-building',action='store_true',help='Preserve both qualified exchanges in a city')
    parser.add_argument('--verify-only',action='store_true',help='Check the archived opening and derive treatment hashes offline')
    run(**vars(parser.parse_args()))
