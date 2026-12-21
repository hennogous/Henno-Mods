"""Run the qualified CSC benchmark on one pinned opening."""
import argparse
from hashlib import sha256
import shutil
from statistics import mean
import time
from pathlib import Path

from driver import load, require, sha, write_json
from economy_factorial import development_package_files, native_profile, package_identity
from full_game_controller.controller import ObserverEliminated
from full_game_controller.load_timing import load_sample
from full_game_results import census
from later_stage_results import stage_census
from lightweight_guidance import replay, service_customer_source
from lightweight_results import compare
from service_proxy_results import STOREKEEPER, base_loss_cohort, chain_funnel, customer_placement_orders, halfway
from surviving_observer import archive_for_recovery


def guidance_targets(stock,lite,full):
    targets = halfway(stock,lite,full)
    for comparison in targets.values():
        comparison['lite_added'] = comparison['lite']-comparison['stock']
        comparison['full_added'] = comparison['full']-comparison['stock']
    elapsed = targets['mean_seconds']
    if elapsed['full_added'] > 0:
        elapsed['practical_target'] = elapsed['stock'] + 0.30 * elapsed['full_added']
        elapsed['meets_practical'] = elapsed['lite'] <= elapsed['practical_target']
    return targets


def benchmark_results(folders, *, through=None, standalone_lite_reference=None):
    """Compare complete runs or a common earlier census, such as Online turn 200."""
    if standalone_lite_reference is not None:
        folders = [*folders,standalone_lite_reference]
    result = compare(folders,through=through,standalone_lite_reference=standalone_lite_reference)
    clocks = {p.name: {int(t): value for t, value in load(p/'measured.json')['clean'].items()
                      if through is None or int(t)<through} for p in folders}
    common = sorted(set.intersection(*(set(clock) for clock in clocks.values())))
    require(len(common) == result['common_popup_free_turns'], 'Inconsistent matched timing scope')
    for folder in folders:
        arm = result['arms'][folder.name]
        arm['loading'] = load_sample(folder)
        # A City Center is already present before its Bakers. Report the
        # Services that need other customer placements as their own cohort.
        storekeeper = arm['services'].get(STOREKEEPER,{}).get('active_chain_turns',0)
        arm['storekeeper_service_turns'] = storekeeper
        arm['non_storekeeper_service_turns'] = arm['active_chain_turns']-storekeeper
        endpoint = arm['endpoint_turn']
        path = folder/f'full-census-{endpoint}.json'
        arm['physical_stages'] = stage_census(census(path,endpoint)['rows'])
        arm['chain_funnel'] = chain_funnel(path,set(load(folder/'source.json')['original_ai']))
        arm['base_retention'] = base_loss_cohort(folder,through=endpoint)
        # A link can vanish one reading before or after the supplier watcher,
        # depending on callback order. Join by the owner's actual district ID.
        # Missing turns describe exposure; saving the deposit cannot guarantee
        # that the rest of the chain would have survived the entire interval.
        losses={(r['player'],r['producer_id']):r for r in arm['base_retention']['first_loss_cases']}
        for episode in arm['service_recovery_episodes']:
            loss=losses.get((episode['player'],episode['producer']))
            if loss and abs(loss['turn']-episode['first_inactive'])<=1:
                episode['last_base_loss']=dict(turn=loss['turn'],plot=loss['supplier_plot'],cause=loss['cause'])
        arm['customer_placement_orders'] = customer_placement_orders(folder,endpoint)
        arm['timing_by_50_turns'] = {}
        for first in range(1,endpoint+1,50):
            last = min(first+49,endpoint)
            seconds = [clocks[folder.name][t] for t in common if first <= t <= last]
            if seconds:
                arm['timing_by_50_turns'][f'{first}-{last}'] = dict(
                    samples=len(seconds),mean=mean(seconds),maximum=max(seconds))
        arm[f'ai_economy_at_{endpoint}'] = arm['economy']
    # Stock, one or more Lite arms and Full use the same common observation
    # windows. Pairwise windows can otherwise credit different Service or
    # popup-free turns to the control and treatment on the same seed.
    measures = {'stock':{}, 'native':{}, 'advanced':{}}
    for folder in folders:
        mode = load(folder/'protocol.json')['mode']
        arm = result['arms'][folder.name]
        wonders = set(load(folder/'stock-controls.json')['wonder_services'])
        services = {key: row['active_chain_turns'] for key,row in arm['services'].items()}
        ordinary = sum(value for key,value in services.items()
                       if key != 'BUILDING_CSC_TAILORS_STAGE_2_SERVICE' and key not in wonders)
        measures[mode][folder.name] = dict(service_turns=services,ordinary_service_turns=ordinary,timing=arm['turn_seconds'])
    if len(measures['stock']) == len(measures['advanced']) == 1:
        stock = next(iter(measures['stock'].values()))
        full = next(iter(measures['advanced'].values()))
        targets = {label:guidance_targets(stock,lite,full) for label,lite in measures['native'].items()}
        if len(targets) == 1:
            result['targets'] = next(iter(targets.values()))
        elif targets:
            result['targets_by_lite_arm'] = targets
    return result


def lite_experiment(candidate):
    flags = ('cue_cache','redundant_base','tile_facts_cache','coalesce_growth_reviews','customer_guard_threshold','retain_base')
    experiment = {key: True for key in flags if candidate.get(key) is True}
    buyer = candidate.get('ready_buyer_value')
    if buyer is not None:
        require(buyer in (8,12), 'Unexpected ready-buyer trial amount')
        experiment['ready_buyer_value'] = buyer
    require(experiment, 'The Lite trial must select a screened policy')
    return experiment


def placement_trial_options(protocol,control_options):
    flags = ('service_customer_pattern','neighboring_service_quarters','linked_customer_sites',
             'weighted_customer_sites','operating_service_customer','operating_supply_guard',
             'bounded_service_placement','allow_weaker_guard_matches')
    controls = {key:value for key,value in control_options.items() if key != 'lite_reference'}
    require(protocol['mode']=='native' and protocol['turn']==250
            and all(protocol.get(key)==value for key,value in controls.items())
            and not any(protocol.get(key) for key in ('observe_supplier_reservations','dumbarton_customer_dose')),
            'The placement candidate must match the ordinary Lite controls in a complete policy run')
    placement = {key:True for key in flags if protocol.get(key) is True}
    clue_limit = protocol.get('customer_clue_limit')
    if clue_limit is not None:
        require(clue_limit in (2,3) and placement.get('service_customer_pattern'),
                'The signed customer candidate must retain its qualified clue limit')
        placement['customer_clue_limit'] = clue_limit
    require(placement.get('service_customer_pattern') or placement.get('bounded_service_placement'),
            'The placement candidate is missing native site guidance')
    return placement


def benchmark_placement_protocol(path):
    """Unscope the verified three-clue replay and pin the resulting Lite bytes."""
    protocol = load(path)
    if protocol['turn'] == 250:
        return protocol
    require(protocol.get('observe_supplier_reservations') and protocol.get('customer_clue_limit') in (2,3)
            and protocol.get('service_customer_pattern') and not protocol.get('dumbarton_customer_dose'),
            'A short reference must be the observed reusable customer clue trial')
    gameplay = (path.parent/'local-gameplay.lua').read_bytes()
    require(sha256(gameplay).hexdigest()==protocol['gameplay_sha256']
            and sha(path.parent/'vocabulary-connectors.sql')==protocol['active_sha256'],
            'Archived customer trial inputs changed')

    def module(endpoint):
        return service_customer_source(
            protocol['seed'], endpoint, protocol.get('neighboring_service_quarters',False),
            linked_group=protocol.get('linked_customer_sites',False),
            weighted_sites=protocol.get('weighted_customer_sites',False),
            clue_limit=protocol['customer_clue_limit']).encode()

    scoped, general = module(protocol['turn']), module(250)
    fixture_line, _, body = scoped.partition(b'\n')
    general_line, _, general_body = general.partition(b'\n')
    # The short replay limits publication to one city and window. The
    # benchmark removes this fixture and the passive observer, keeping
    # the solver, eligibility and native SQL exactly as tested.
    require(fixture_line.startswith(b'local serviceCustomerTrial={')
            and general_line==b'local serviceCustomerTrial=nil' and body==general_body
            and gameplay.count(scoped)==1, 'Expected one city-scoped customer trial module')
    return {**protocol, 'turn':250, 'observe_supplier_reservations':False,
            'gameplay_sha256':sha256(gameplay.replace(scoped,general,1)).hexdigest()}


def recovery_flags(paths):
    save = Path(paths['save'])
    if 'save_sha256' in paths:
        require(sha(save)==paths['save_sha256'], 'The archived recovery save changed')
    return dict(resume_save=save,restore_profile=Path(paths['preferences']),
                surviving_observer=bool(paths.get('surviving_observer')))


def run(root, reference, roster_source, seed, lite_restore_profile=None,lite_resume_save=None,
        full_resume_save=None, after=None, lite_reference=None, candidate_reference=None,
        candidate_only=False, rhai5_pin=None, rhai5_stock=False):
    study = load(reference / 'study.json')
    game = load(roster_source)['game']
    endpoint = game['endpoint']
    require((game['size'], game['speed'], len(game['roster']), endpoint) in
            [('large','standard',10,500), ('small','online',6,200), ('small','online',6,250)],
            'Unexpected benchmark format')
    map_name = f"{game['size'].title()} Continents"
    map_settings = f"{map_name}, {game['speed'].title()}"
    game.update(game_seed=seed + 1)
    study.update(seeds=[seed], endpoint=endpoint)
    if game['speed'] == 'online':
        study['comparison'] = 'Stock, qualified responsive AI Lite and AI Full on Small Continents, Online.'
    study['pins']['seeds'] = {str(seed): game}
    native = load(reference / '281126037' / 'lite-responsive-trade-t200' / 'protocol.json')
    options = {k: native[k] for k in ('deposit_cues', 'layout_floor', 'frontier',
               'release_ambiguous_floor', 'vocabulary', 'service_guidance', 'chain_opportunities',
               'supply_guard', 'customer_standing', 'operating_customer', 'responsive_reviews',
               'city_buildings', 'producer_value')}
    if lite_reference is not None:
        candidate = load(lite_reference)
        require(candidate['mode']=='native' and all(candidate[k]==value for k,value in options.items()),
                'Unexpected Lite trial controls')
        experiment = lite_experiment(candidate)
        options.update(experiment)
        options['lite_reference'] = lite_reference
        study['lite_candidate'] = dict(experiment=experiment,gameplay_sha256=candidate['gameplay_sha256'])
        if candidate['active_sha256'] != native['active_sha256']:
            study['lite_candidate']['active_sha256'] = candidate['active_sha256']
        native = candidate
    rhai5 = load(rhai5_pin) if rhai5_pin is not None else None
    require(not rhai5_stock or rhai5 is not None, 'The RHAI5 stock control needs the pinned RHAI5 build')
    placement_label = f'lite-{"rhai5" if rhai5 else "placement"}-t{endpoint}'
    require(not candidate_only or candidate_reference is not None, 'Select the candidate to benchmark as Lite')
    if candidate_reference is not None:
        # A fresh comparison reuses both policies byte for byte. The candidate
        # builds from the qualified control's hashes, then adds its separately
        # validated overlays. A short reference must show that its city
        # fixture was the only gameplay difference from the general policy.
        require(lite_reference is not None and endpoint>=250,
                'The placement confirmation requires its qualified Lite control and a full benchmark')
        prior=candidate_reference.parent
        require((prior/'measured.json').is_file() and load(prior/'session-closed.json')['verified'],
                'The placement reference must have completed and restored settings')
        placement=benchmark_placement_protocol(candidate_reference)
        placement_flags=placement_trial_options(placement,options)
        placement_options={**options,**placement_flags}
        study['comparison'] = (f'Stock, AI Lite placement candidate and AI Full on {map_settings}.'
                               if candidate_only else
                               f'Stock, qualified AI Lite, placement candidate and AI Full on {map_settings}.')
        study['placement_candidate'] = dict(experiment=placement_flags,gameplay_sha256=placement['gameplay_sha256'],
                                            active_sha256=placement['active_sha256'])
        if game['size']=='large':
            study['pins']['configuration'] = f'{map_settings}, Prince, Gathering Storm'
            study['pins']['turns'] = list(range(25,endpoint+1,25))
    if rhai5:
        require(candidate_only and after is not None, 'RHAI5 adds a pair to the matched candidate benchmark')
        study['pins']['packages']['rhai5'] = rhai5
        study['mods'].append(rhai5['name'])
        study['comparison'] = f'AI Lite and AI Full with RHAI5 on the matching {map_name} seed.'
        if game['size']=='large' and rhai5_stock:
            study['comparison'] = f'Stock, AI Lite and AI Full with RHAI5 on {map_settings}.'
    root.mkdir(parents=True, exist_ok=True)
    if (root / 'study.json').exists():
        require(load(root / 'study.json') == study, 'Saved benchmark configuration differs')
    else:
        write_json(root / 'study.json', study)
    if after:
        print('Waiting for completed predecessor',after,flush=True)
        while not (after/'comparison.json').is_file():
            time.sleep(15*60)
    if rhai5:
        baseline = load(after/'study.json')
        require(baseline['pins']['seeds']==study['pins']['seeds']
                and baseline['placement_candidate']==study['placement_candidate'],
                'RHAI5 requires the same seeds, roster and Lite policy as the original benchmark')
    package = Path(study['pins']['packages']['csc']['path'])
    qualification = load(reference / 'qualification-package.json')

    def verify_package():
        differences = [name for name, digest in qualification.items() if sha(package / name) != digest]
        require(not differences, 'Installed CSC differs from qualified package: ' + ', '.join(differences))
        pins = study['pins']
        ce = pins['packages']['ce']
        require(development_package_files(Path(ce['path'])) == ce['files'], 'Installed CE build changed')
        if rhai5:
            path = Path(rhai5['path'])
            identity, metadata = package_identity(path)
            require(identity==rhai5['id'] and metadata.attrib['version']==rhai5['version']
                    and development_package_files(path)==rhai5['files'], 'Installed RHAI5 build changed')
        require(native_profile(Path(pins['binary'])) == (pins['executable_sha256'],pins['core_sha256']),
                'Civ executable or GameCore changed')

    verify_package()
    shutil.copyfile(reference / 'candidate.modinfo', root / 'candidate.modinfo')
    folder = root / str(seed)
    if lite_restore_profile is not None:
        require(lite_restore_profile.is_file(), 'Missing original player profile')
        options['restore_profile'] = lite_restore_profile
    options['resume_save'] = lite_resume_save
    arms = [('prepare', 'opening', {}), ('stock', f'stock-t{endpoint}', {}),
            ('native', f'lite-t{endpoint}', options), ('prepare-advanced', 'prepare-advanced', {}),
            ('advanced', f'full-t{endpoint}', dict(ce_opening=True, as_installed=True, deposit_cues=True,
                                           resume_save=full_resume_save))]
    if candidate_only:
        arms[2]=('native',placement_label,{**placement_options,'resume_save':lite_resume_save,
                                          **({'restore_profile':lite_restore_profile} if lite_restore_profile else {})})
    elif candidate_reference is not None:
        arms.insert(3,('native',placement_label,placement_options))
    if rhai5:
        # A separate turn-one save records RHAI5 as a game dependency from
        # the start. Recreate it for CE and verify its generated map/seats.
        arms = [(mode, f'full-rhai5-t{endpoint}' if mode=='advanced' else label, {**flags,'rhai5':True})
                for mode,label,flags in arms if mode!='stock']
        if rhai5_stock:
            # Run the RHAI5 control from Lite's opening using only CSC
            # gameplay. No CE package or CSC guidance is enabled here.
            arms.append(('stock', f'stock-rhai5-t{endpoint}', {'rhai5':True}))
    saves = Path(study['pins']['saves'])
    for mode, label, flags in arms:
        opening = mode.startswith('prepare')
        arm = folder / label
        receipt = arm / ('checkpoint.json' if opening else 'measured.json')
        if not receipt.is_file():
            recovery = root / (label + '-recovery.json')
            if recovery.exists() and not opening:
                flags.update(recovery_flags(load(recovery)))
            if not opening and not flags.get('surviving_observer') and (arm/'observer-eliminated.json').is_file():
                # The launcher itself may have stopped after the game closed.
                # A new invocation can finish the same recorded recovery.
                flags.update(recovery_flags(archive_for_recovery(arm,recovery,saves)))
            verify_package()
            print('Starting', label, flush=True)
            try:
                replay(root, seed, mode, 1 if opening else endpoint, label=label, **flags)
            except ObserverEliminated:
                if opening or flags.get('surviving_observer'):
                    raise
                paths = archive_for_recovery(arm,recovery,saves)
                verify_package()
                print('Resuming', label, 'from', Path(paths['save']).stem, flush=True)
                replay(root,seed,mode,endpoint,label=label,**{**flags,**recovery_flags(paths)})
        require(receipt.is_file(), 'Missing ' + str(receipt))
        if mode == 'native':
            actual = load(folder / label / 'protocol.json')
            expected = placement if label==placement_label else native
            require(all(actual[k] == expected[k] for k in ('gameplay_sha256', 'active_sha256')),
                    'Lite differs from the qualified treatment')
        print('Verified', label, flush=True)
    verify_package()
    folders = [folder / name for mode, name, _ in arms if not mode.startswith('prepare')]
    # Each arm has validated its full census and saved its usable timing
    # intervals. An endpoint autosave may precede the final UI clock.
    result = benchmark_results(folders)
    if rhai5:
        baseline_folder = after / str(seed)
        opening = load(baseline_folder/'opening/source.json')
        rhai_opening = load(folder/'opening/source.json')
        result['original_opening_matches'] = opening==rhai_opening
        if result['original_opening_matches']:
            originals = [baseline_folder/name for name in (
                f'stock-t{endpoint}', f'lite-placement-t{endpoint}', f'full-t{endpoint}')]
            all_arms = 'six' if rhai5_stock else 'five'
            write_json(root/f'comparison-all-{all_arms}.json', benchmark_results([*originals,*folders]))
    write_json(root / 'comparison.json', result)
    if game['speed'] == 'online' and endpoint > 200:
        # Keep the new opening comparable with the three prior Online seeds.
        write_json(root / 'comparison-through-200.json', benchmark_results(folders,through=200))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('reference', type=Path)
    parser.add_argument('roster_source', type=Path)
    parser.add_argument('seed', type=int)
    parser.add_argument('--lite-restore-profile', type=Path)
    parser.add_argument('--lite-resume-save', type=Path)
    parser.add_argument('--full-resume-save', type=Path)
    parser.add_argument('--after', type=Path, help='Wait for the preceding comparison to finish before using Civ')
    parser.add_argument('--lite-reference', type=Path, help='Pin an already screened Lite trial protocol on the new seed')
    parser.add_argument('--candidate-reference', type=Path, help='Pin a verified native placement candidate')
    parser.add_argument('--candidate-only', action='store_true', help='Use the candidate as the only Lite arm')
    parser.add_argument('--rhai5-pin', type=Path, help='Add the pinned RHAI5 Lite and Full pair after the original comparison')
    parser.add_argument('--rhai5-stock', action='store_true', help='Finish the RHAI5 benchmark with CSC guidance disabled')
    run(**vars(parser.parse_args()))
