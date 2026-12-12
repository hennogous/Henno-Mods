"""Compare stock, qualified Lite, candidate Lite and Full across matched seeds."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json

from driver import load, require, sha, write_json
from full_game_results import census, native_rows, segments
from large_guidance_benchmark import benchmark_results, guidance_targets
from service_proxy_results import STOREKEEPER


ARMS = ('stock','qualified_lite','candidate_lite','full')


def weighted_searches(path):
    counts = Counter()
    publishes = Counter()
    with path.open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_LITE_WEIGHTED_SITE_SEARCH\t' in line:
                _,_,_,_,terms,attempts = line.split('CSC_LITE_WEIGHTED_SITE_SEARCH\t',1)[1].split()
                counts['reviews'] += 1
                counts['max_vectors'] = max(counts['max_vectors'],int(terms))
                counts['max_subsets'] = max(counts['max_subsets'],int(attempts))
                counts['reviews_over_vector_limit'] += int(terms)>30
            elif 'CSC_LITE_SERVICE_SITE_PATTERN\t' in line and 'CSC_AI_SERVICE_SITE_WEIGHTED_' in line:
                _,_,_,host,_,_,_ = line.split('CSC_LITE_SERVICE_SITE_PATTERN\t',1)[1].split()
                publishes[host] += 1
    return dict(search_counts=counts,publications_by_customer=publishes)


def operating_service_cities(path,matched_turns):
    """Resolve each observed non-Storekeeper producer to its recorded city."""
    cities = defaultdict(set)
    active = defaultdict(set)
    with path.open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_QUARTER_WATCH_SITE\t' in line:
                fields = dict(token.split('=',1) for token in
                    line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split('\t') if '=' in token)
                if 'districtID' in fields:
                    cities[int(fields['player']),fields['districtID']].add(int(fields['city']))
            elif 'CSC_MILESTONE_SERVICE_LINK\t' in line:
                turn,player,_,_,service,producer,_ = line.split('CSC_MILESTONE_SERVICE_LINK\t',1)[1].split()
                if service!=STOREKEEPER and int(turn) in matched_turns:
                    active[service].add((int(player),producer))
    result = {}
    all_cities = set()
    for service,producers in active.items():
        recognized = {(player,next(iter(cities[player,producer]))) for player,producer in producers
                      if len(cities[player,producer])==1}
        all_cities.update(recognized)
        result[service] = dict(cities=sorted(recognized),unresolved_producers=sum(
            len(cities[player,producer])!=1 for player,producer in producers))
    return dict(by_service=result,distinct_cities=len(all_cities))


def bounded_policy_receipts(path):
    """Count the proposed decisions separately from confirmed construction and Services."""
    markers = {
        'CSC_LITE_NEIGHBOR_CUSTOMER': 'cross_city_customer_cues',
        'CSC_LITE_QUARTER_CUSTOMER_SPACE': 'quarter_plans_with_customer_space',
        'CSC_LITE_QUARTER_WORKING_CUSTOMER': 'quarter_plans_with_working_customer',
        'CSC_LITE_OPERATING_SUPPLY_GUARD': 'operating_supplier_deductions',
    }
    counts = Counter()
    identities = defaultdict(set)
    with path.open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            fields = line.rstrip().split('\t')
            prefix = fields[0].rsplit(maxsplit=1)
            marker = prefix[-1] if prefix else ''
            if marker in markers and len(fields)>=5:
                key = markers[marker]
                counts[key] += 1
                # The round is the first field after the marker. Remaining
                # fields identify the city and the footprint or rule.
                identities[key].add(tuple(fields[2:]))
    return {key:dict(observations=counts[key],distinct_choices=len(identities[key]))
            for key in markers.values()}


def policy_identity(folder, protocol):
    # ModInUse packages share the old connector hashes. Check the actual
    # per-release Lua, SQL and manifest before pooling several maps.
    files = protocol.get('lite_release') or {}
    for path, digest in files.items():
        require(sha(folder/'lite-release'/path)==digest, 'Archived Lite payload changed: '+path)
    return protocol['gameplay_sha256'], protocol['active_sha256'], files


def expansion(folder):
    """Track early expansion separately from population gained or lost in war."""
    seats = set(map(str, load(folder/'source.json')['original_ai']))
    parts = list(segments(folder,251))
    data = {p:dict(cities={}, purchases=0, selected=0, reached_cost=0) for p in sorted(seats)}
    for t in (50,100,150,200,250):
        path = folder/f'full-census-{t}.json'
        if path.exists():
            cities = Counter(row.split('\t',1)[0] for kind,row in census(path,t)['rows'] if kind=='CITY')
            for p in seats:
                data[p]['cities'][t] = cities[p]
    if not all((part/name).is_file() for part,_,_ in parts
               for name in ('AI_CityBuild.csv','City_BuildQueue.csv')):
        return dict(players={p:dict(cities=r['cities']) for p,r in data.items()}, production_observed=False)
    owners = defaultdict(set)
    for row in native_rows(parts,'AI_CityBuild.csv'):
        if len(row)>6:
            owners[row[2]].add(row[1])
            if row[1] in seats and row[5]=='UNIT_SETTLER':
                key = 'purchases' if 'PURCHASE' in row[2] else 'selected'
                data[row[1]][key] += 1
    # The queue omits player IDs. Captured or reused names are ambiguous.
    # Crossing the listed cost is a spending measurement, not a city count.
    unresolved = 0
    for row in native_rows(parts,'City_BuildQueue.csv'):
        if len(row)<6 or row[3]!='UNIT_SETTLER' or float(row[4])<float(row[5]):
            continue
        ids = owners[row[1]]
        if len(ids)!=1:
            unresolved += 1
        elif ids <= seats:
            data[next(iter(ids))]['reached_cost'] += 1
    return dict(players=data, production_observed=True, unresolved_cost_crossings=unresolved)


def compare_campaign(fixtures):
    """Use each seed's four-way intersection, then pool sums and timings."""
    trials = {}
    policy_hashes = None
    for folders in fixtures:
        protocols = [load(p/'protocol.json') for p in folders]
        require([p['mode'] for p in protocols]==['stock','native','native','advanced'],
                'Expected stock, qualified Lite, candidate Lite and Full in order')
        seeds = {p['seed'] for p in protocols}
        require(len(seeds)==1 and {p['turn'] for p in protocols}=={250},
                'All four arms must use the same seed through turn 250')
        require(all(load(p/name)['verified'] for p in folders
                    for name in ('session-closed.json','preferences-restored.json')),
                'Each arm needs a completed controller session and restored settings')
        # Full requires a separate CE opening. benchmark_results verifies
        # its map and roster. Both native Lite arms reuse the stock save.
        require(len({p['shared_save'] for p in protocols[:3]})==1, 'Stock and Lite openings differ')
        hashes = [policy_identity(folder,p) for folder,p in zip(folders,protocols)]
        if policy_hashes is None:
            policy_hashes = hashes
        require(hashes==policy_hashes, 'Campaign arms use different policy hashes across seeds')
        seed = next(iter(seeds))
        require(seed not in trials, 'A seed can only be pooled once')
        result = benchmark_results(folders)
        matched_turns = set(result['common_service_turns'])
        trials[seed] = dict(common_service_samples=result['common_service_samples'],
            expansion={arm:expansion(folder) for arm,folder in zip(ARMS,folders)},
            common_popup_free_turns=result['common_popup_free_turns'],
            arms={arm:result['arms'][folder.name] for arm,folder in zip(ARMS,folders)},
            qualified_targets=result['targets_by_lite_arm'][folders[1].name],
            candidate_targets=result['targets_by_lite_arm'][folders[2].name],
            weighted_site_searches=weighted_searches(folders[2]/'Lua.log'),
            operating_service_cities={arm:operating_service_cities(folder/'Lua.log',matched_turns)
                                      for arm,folder in zip(ARMS,folders)})
        if protocols[2].get('bounded_service_placement') or protocols[2].get('operating_supply_guard'):
            trials[seed]['bounded_policy_receipts'] = bounded_policy_receipts(folders[2]/'Lua.log')

    require(trials, 'Give at least one matched seed')
    sample_count = sum(r['common_popup_free_turns'] for r in trials.values())
    pooled = {}
    for arm in ARMS:
        services = defaultdict(Counter)
        orders = defaultdict(Counter)
        time_sum = late_sum = late_count = 0
        max_time = late_max = 0
        losses = defaultdict(Counter)
        known_losses = known_endpoints = True
        for result in trials.values():
            row = result['arms'][arm]
            endpoint = row.get('endpoint_services')
            known_endpoints = known_endpoints and endpoint is not None
            for name,service in row['services'].items():
                services[name]['turns'] += service['active_chain_turns']
                services[name]['distinct_links'] += service['chains']
            if endpoint:
                for name,count in endpoint['counts'].items():
                    services[name]['active_at_endpoint'] += count
            for host,counts in row['customer_placement_orders'].items():
                orders[host].update(counts)
            time_sum += row['turn_seconds']['mean']*result['common_popup_free_turns']
            max_time = max(max_time,row['turn_seconds']['maximum'])
            late = row['timing_by_50_turns'].get('201-250')
            if late:
                late_sum += late['mean']*late['samples']
                late_count += late['samples']
                late_max = max(late_max,late['maximum'])
            known_losses = known_losses and row['last_supplier_losses_by_material'] is not None
            for material,counts in (row['last_supplier_losses_by_material'] or {}).items():
                losses[material].update(counts)
        for service in services.values():
            service.setdefault('turns',0)
            service.setdefault('distinct_links',0)
            service['active_at_endpoint'] = service['active_at_endpoint'] if known_endpoints else None
        pooled[arm] = dict(services=dict(services),customer_placement_orders=dict(orders),
            last_supplier_losses_by_material=dict(losses) if known_losses else None,
            non_storekeeper_turns=sum(s['turns'] for k,s in services.items() if k!=STOREKEEPER),
            storekeeper_turns=services.get(STOREKEEPER,{}).get('turns',0),
            total_service_turns=sum(s['turns'] for s in services.values()),
            non_storekeeper_cities=sum(r['operating_service_cities'][arm]['distinct_cities'] for r in trials.values()),
            timing=dict(mean=time_sum/sample_count,maximum=max_time,samples=sample_count,
                        late_mean=late_sum/late_count if late_count else None,late_samples=late_count,
                        late_maximum=late_max if late_count else None))

    # Apply the same stock/Full denominators to both Lite arms. Sum Service
    # turns and weight elapsed means by the number of comparable turns.
    pooled_targets = {}
    for lite,target_name in (('qualified_lite','qualified_targets'),('candidate_lite','candidate_targets')):
        modes = ('stock',lite,'full')
        names = ('stock','lite','full')
        measures = [dict(service_turns={k:v['turns'] for k,v in pooled[mode]['services'].items()},
                         timing=pooled[mode]['timing'],ordinary_service_turns=sum(
                            result[target_name]['ordinary_service_turns'][name] for result in trials.values()))
                    for mode,name in zip(modes,names)]
        pooled_targets[lite] = guidance_targets(*measures)
    return dict(seeds=trials,pooled=pooled,pooled_targets=pooled_targets)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed',dest='fixtures',type=Path,required=True,action='append',nargs=4,
                        metavar=('STOCK','QUALIFIED_LITE','CANDIDATE_LITE','FULL'))
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    report=compare_campaign(args.fixtures)
    if args.output:
        write_json(args.output,report)
    else:
        print(json.dumps(report,indent=2))
