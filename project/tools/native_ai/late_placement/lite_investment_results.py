"""Compare T250 investments on the same recorded turns in all selected arms.

The report keeps the two industries covered by Full's managed profiles
separate from the overall gameplay result. Use the same seeds and common
timing sample for both the candidate and the incumbent.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from driver import load, require, sha
from large_guidance_benchmark import benchmark_results
from lite_customer_investment_results import opportunities, totals
from lite_full_comparison import verify_session
from lite_supply_comparison import verify_game
from lite_supply_history import summarize
from service_proxy_results import STOREKEEPER


def measures(arm):
    services = {k:v['active_chain_turns'] for k,v in arm['services'].items()}
    common = sum(n for k,n in services.items() if k.startswith(
        ('BUILDING_CSC_BAKERS_', 'BUILDING_CSC_TAILORS_')))
    total = sum(services.values())
    return dict(total=total, non_storekeeper=total-services.get(STOREKEEPER,0),
                bakers_tailors=common, apothecaries=sum(n for k,n in services.items()
                    if k.startswith('BUILDING_CSC_APOTHECARIES_')),
                mean_seconds=arm['turn_seconds']['mean'])


def pool(games):
    """Add Service counts. Weight wall time by shared popup-free turns."""
    result = {}
    profiles = set(games[0]['profiles'])
    require(all(set(g['profiles'])==profiles for g in games),'Missing arm on one or more seeds')
    samples = sum(g['samples'] for g in games)
    require(samples>0,'Missing common turn times')
    for profile in sorted(profiles):
        arms = [game['profiles'][profile] for game in games]
        counts = Counter()
        for arm in arms:
            counts.update(arm['performance'])
        counts['mean_seconds'] = sum(a['performance']['mean_seconds']*g['samples']
                                      for a,g in zip(arms,games))/samples
        result[profile] = dict(counts)
    # A non-positive Full gain has no meaningful percentage target.
    # Retain the raw differences, including when Lite beats stock on time.
    if 'stock' in profiles and 'full' in profiles:
        for name in sorted(profiles-{'stock','full'}):
            current = result[name]
            delta, share = {}, {}
            for key,base in result['stock'].items():
                gain = result['full'][key]-base
                delta[key] = current[key]-base
                share[key] = delta[key]/gain if gain>0 else None
            current.update(added=delta,share=share)
    return result


def compare_seed(root, seed, profiles):
    folder = root/str(seed)
    spec = load(root/'study.json')
    require(seed in spec['seeds'], 'Unknown seed')
    paths = {}
    for profile in profiles:
        full = profile=='full'
        lite = profile not in ('stock','full')
        opening = folder/('prepare-advanced' if full else 'opening')
        save = load(opening/'checkpoint.json')['sha256']
        require(sha(opening/'opening.Civ6Save')==save, 'Opening save changed')
        arm = folder/((f'lite-standalone-{profile}' if lite else profile)+'-t250')
        ids = [spec['pins']['packages']['csc']['id']]
        if full:
            ids.append(spec['pins']['packages']['ce']['id'])
        verify_session(arm,ids)
        if lite:
            verify_game(root,arm,seed,profile,save)
        else:
            p = load(arm/'protocol.json')
            require(p['seed']==seed and p['shared_save']==save and p['turn']==250 and
                    p['mode']==('advanced' if full else 'stock') and not p.get('rhai5'),
                    'Unexpected benchmark protocol')
        require(load(arm/'source.json')==load(folder/'opening/source.json'), 'Different map or seats')
        paths[profile] = arm

    data = benchmark_results(list(paths.values()))
    results = {}
    for profile,path in paths.items():
        arm = data['arms'][path.name]
        require(not arm['unresolved_service_samples'], 'Unknown Service recipient in '+str(path))
        series = summarize(path)
        # Keep buyer opportunities alongside all observed outcomes. The
        # latter also include unassisted placements, purchases and captures.
        out = {k:arm[k] for k in ('services','placement_by_quarter','foundation_completion',
               'chain_funnel','customer_placement_orders','service_interruptions','service_resumptions',
               'economy','turn_seconds','timing_by_50_turns','quarters','planner_processing')}
        out.update(performance=measures(arm),endpoint=arm.get('endpoint_services'),
                   retention=series['cohorts'],supply_gaps=series['supply_service_gaps'])
        if profile=='full':
            out['coverage'] = load(path/'full-coverage.json')
        elif profile!='stock':
            cases = list(opportunities(path))
            out['opportunities'] = totals(cases)
            out['by_host'] = {h:totals([r for r in cases if r['host']==h])
                              for h in sorted({r['host'] for r in cases})}
        results[profile] = out
    return dict(seed=seed,samples=data['common_popup_free_turns'],
                service_readings=data['common_service_samples'],profiles=results)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--seeds',type=int,nargs='+')
    parser.add_argument('--arms',nargs='+',required=True)
    args = parser.parse_args()
    seeds = args.seeds or load(args.root/'study.json')['seeds']
    require(len(set(seeds))==len(seeds) and len(set(args.arms))==len(args.arms),'Repeated game')
    games = [compare_seed(args.root,s,args.arms) for s in seeds]
    print(json.dumps(dict(games=games,pooled=pool(games)),indent=2))
