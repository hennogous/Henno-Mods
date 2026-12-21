"""Compare T250 investments on the same recorded turns in all selected arms.

The report keeps the two industries covered by Full's managed profiles
separate from the overall gameplay result. Use the same seeds and common
timing sample for both the candidate and the incumbent.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from driver import load, require, sha
from full_game_controller.load_timing import summarize_loads
from full_game_results import census, customer_coverage, quarter_rows
from later_stage_results import service_durations
from large_guidance_benchmark import benchmark_results
from lite_customer_investment_results import early_conversion, opportunities, totals
from lite_full_comparison import verify_session
from lite_supply_comparison import verify_game
from lite_supply_history import summarize, events
from service_proxy_results import STOREKEEPER


def base_catalogue(paths):
    """Prefer the in-game database. Older runs exported the same tags at T1."""
    catalogues = {frozenset(map(tuple,load(p/'base-tags.json'))) for p in paths
                  if (p/'base-tags.json').is_file()}
    if not catalogues:
        # Use the matched game's own catalogue. Shared deposits such as Flax
        # count independently for each industry to which they were mapped.
        for opening in {p.parent/'opening-map.json.gz' for p in paths}:
            if opening.is_file():
                with gzip.open(opening) as stream:
                    rows = json.load(stream).get('material_tags',[])
                tags = frozenset((r['tag'].removeprefix('CLASS_CSC_').removesuffix('_BASE'),r['type'])
                                 for r in rows if r['tag'].startswith('CLASS_CSC_')
                                 and r['tag'].endswith('_BASE'))
                if tags:
                    catalogues.add(tags)
    require(len(catalogues)<=1,'Different material definitions in matched games')
    return next(iter(catalogues),frozenset())


def foundation_access(path, tags):
    """Split owned supply from possible border growth using the loaded map's tags.

    An unclaimed adjacent resource is prospective only. Ownership, improvement
    and activation can each come later. Never credit another player's land.
    """
    seats = set(load(path/'source.json')['original_ai'])
    with (path/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        foundations, _, _ = events(lines,seats)
        lines.seek(0)
        neighbors = {}
        for line in lines:
            if 'CSC_QUARTER_WATCH_NEIGHBOR\t' not in line or 'event=foundation' not in line:
                continue
            row = dict(part.split('=',1) for part in line.rstrip().split('\t')[1:] if '=' in part)
            key = int(row['turn']),int(row['plot'])
            ring = neighbors.setdefault(key,set())
            if int(row['district']) < 0:
                ring.add((int(row['owner']),row['resource']))
    grouped = {kind:dict(starts=0,operated=0)
               for kind in ('owned_viable','owned_uncounted','unclaimed','foreign_only','no_base','unknown')}
    for (pid,plot,_),q in foundations.items():
        sites = neighbors.get((q['turn'],plot))
        family = q['industry'].removeprefix('DISTRICT_CSC_').removesuffix('_QUARTER')
        owners = {owner for owner,resource in sites or () if (family,resource) in tags}
        if q['base']:
            group = 'owned_viable'
        elif sites is None or not any(name==family for name,_ in tags):
            group = 'unknown'
        elif pid in owners:
            # ReadSuppliers checks improvement viability and visibility in
            # addition to ownership. Keep failures out of the barren group.
            group = 'owned_uncounted'
        elif -1 in owners:
            group = 'unclaimed'
        else:
            group = 'foreign_only' if owners else 'no_base'
        grouped[group]['starts'] += 1
        grouped[group]['operated'] += int(q['first_base'] is not None)
    return grouped


def early_customers(rows):
    """Keep 100 turns to convert an available offer into a running exchange.

    All early opportunities enter the denominator, even the ones never
    nominated. Report counts alongside the ratio so a planner cannot look
    successful just by dropping hard cases. Pool by summing both counts.
    """
    early = [r for r in rows if r['first'] <= 150]
    served = sum(r['planned_seller_turns'] for r in early)
    return dict(opportunities=len(early), founded=sum(bool(r['foundation']) for r in early),
                matched=sum(r['matching_prior'] for r in early),
                resolved=sum(r['planned_seller'] is not None for r in early),
                served=sum(r['planned_seller_first'] is not None for r in early),
                seller_turns=served, per_opportunity=served/len(early) if early else None)


def measures(arm):
    services = {k:v['active_chain_turns'] for k,v in arm['services'].items()}
    common = sum(n for k,n in services.items() if k.startswith(
        ('BUILDING_CSC_BAKERS_', 'BUILDING_CSC_TAILORS_')))
    total = sum(services.values())
    return dict(total=total, non_storekeeper=total-services.get(STOREKEEPER,0),
                bakers_tailors=common, apothecaries=sum(n for k,n in services.items()
                    if k.startswith('BUILDING_CSC_APOTHECARIES_')),
                mean_seconds=arm['turn_seconds']['mean'])


def customer_map(paths):
    """Share the district relationships across matched controls, including stock.

    The private rows are generated from the loaded interactions and include
    unique replacements. Stock has no such rows of its own. Only use the
    district identities, never another profile's scores or game decisions.
    """
    mappings = set()
    for path in paths:
        pairs = frozenset((quarter,host) for host,quarter,*_ in load(path/'stock-controls.json')['placements']
                          if quarter and quarter.startswith('DISTRICT_CSC_')
                          and host not in ('DISTRICT_CITY_CENTER','DISTRICT_WONDER'))
        if pairs:
            mappings.add(pairs)
    require(len(mappings)<=1,'Different customer relationships in matched games')
    result = defaultdict(set)
    for quarter,host in next(iter(mappings),()):
        result[quarter.removeprefix('DISTRICT_CSC_').removesuffix('_QUARTER')].add(host)
    return result


def district_starts(path, *, surveys=None):
    """Read the last completed planning window before each foundation.

    The floor review starts a fresh survey for this player, city and
    industry. The supply trace follows arbitration. Do not retain an
    earlier suggestion if the next survey withdrew it or found no target.
    A foundation can follow an older contract, so this measures overlap
    with a recent plan, independently of the native nomination clock.
    """
    starts = defaultdict(list)
    plans = defaultdict(dict)
    screens = {}
    reasons = {'CSC_VOCAB_FOG_DEFERRED': 'incomplete', 'CSC_LITE_NO_BASE': 'no_base',
               'CSC_TRIAL_NO_LAYOUT': 'rejected_penalty'}
    founders = {}
    kinds = {}
    with (path/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            if ('CSC_LITE_NO_BASE\t' in line or 'CSC_TRIAL_NO_LAYOUT\t' in line
                    or 'CSC_VOCAB_FOG_DEFERRED\t' in line):
                marker,turn,player,city,industry = line.rstrip().split('\t')
                screens[int(player),int(city),industry,int(turn)] = reasons[marker.rsplit(': ',1)[-1]]
                continue
            if 'CSC_FLOOR_REVIEW\t' in line or 'CSC_LIGHT_PLAN_SUPPLY\t' in line:
                marker,turn,player,city,industry,site,*tail = line.rstrip().split('\t')
                stamp = int(player),int(city),industry,int(turn)
                published = marker.endswith('CSC_LIGHT_PLAN_SUPPLY')
                if not published:
                    # The survey can find a layout but later yield to a
                    # competing plan. Keep the pre-arbitration category
                    # separate from the final site suggestion below.
                    good,floor,target = tail[:3]
                    if site=='0':
                        screens[stamp]='no_sites'
                    elif int(target)>=0:
                        screens[stamp]='target'
                    elif stamp not in screens:
                        screens[stamp] = ('ordinary_penalty' if floor=='true'
                                          else 'rejected' if good=='0' else 'no_pattern')
                plans[stamp[:3]][stamp[3]] = int(site) if published else None
                continue
            if 'CSC_QUARTER_WATCH_' not in line:
                continue
            tag,_,fields = line.split('CSC_QUARTER_WATCH_',1)[1].partition('\t')
            if tag not in ('DISTRICT_INDEX','OTHER_DISTRICT','SITE'):
                continue
            row = dict(f.split('=',1) for f in fields.strip().split('\t') if '=' in f)
            if tag=='DISTRICT_INDEX':
                kinds[row['index']] = row['districtType']
            elif row.get('event')=='foundation':
                key = int(row['player']),int(row['city'])
                starts[key].append((int(row['turn']),int(row['plot']),kinds[row['district']]))
                if tag=='SITE':
                    turn = int(row['turn'])
                    history = plans[key[0],key[1],row['quarterType']]
                    # The normal 12-turn fallback bounds this retrospective
                    # comparison. Never resolve same-turn callback ordering
                    # by guessing which action the engine saw first.
                    previous = max((t for t in history if turn-12<=t<turn),default=None)
                    founders[key[0],int(row['districtID'])] = dict(
                        city=key, founded=turn, plot=int(row['plot']), industry=row['quarterType'],
                        base=int(row['base']), supplied=int(row['base'])>0,
                        earlier_review=previous, suggested=history.get(previous),
                        screen=screens.get((*key,row['quarterType'],previous),'unobserved'))
    if surveys is not None:
        # A diagnostic can join this sparse history to the winning request.
        # Preserve withdrawals and the distinction between the solver
        # finding a site and the publisher selecting it after arbitration.
        for key,history in plans.items():
            surveys[key]={t:(screens.get((*key,t),'unobserved'),site)
                          for t,site in history.items()}
    return starts,founders


def source_cities(starts, founders, seats, links, shared):
    """Track where a Service originates, even if its buyer is in another city.

    City names and internal IDs can move to different settlements on a replay.
    Match only original founders on the same centre tile. A captured Quarter
    has a new producer identity and stays in the unattributed remainder.
    """
    centers = {}
    for key, districts in starts.items():
        sites = [(turn,plot) for turn,plot,d in districts if d=='DISTRICT_CITY_CENTER']
        if key[0] in seats and len(sites)==1:
            centers[key] = sites[0]
    earned = Counter()
    for link in links:
        if link['player'] in seats:
            earned[link['player'], link['source']] += len(shared.intersection(link['turns']))
    rows = []
    for producer,record in sorted(founders.items()):
        key=record['city']
        if key[0] not in seats:
            continue
        settled,plot = centers.get(key,(None,None))
        rows.append(dict(record,player=key[0],center=plot,settled=settled,turns=earned.pop(producer,0)))
    return dict(centers=sorted((key[0],plot,t) for key,(t,plot) in centers.items()),
                quarters=rows,other_turns=sum(earned.values()))


def foundation_mix(quarters, through=150):
    """Split Service output by redundancy at placement, keeping exposure visible.

    Count a distinct Quarter once, even if it served multiple customers.
    Early starts get 100 or more turns of follow-up in the T250 study.
    Use the original owner's measured links only. Deposits acquired after
    placement cannot promote the original site to a better cohort.
    """
    mix={}
    for q in quarters:
        group=('none','single','multiple')[min(q['base'],2)]
        row=mix.setdefault(group,dict(founded=0,operated=0,turns=0,early=0,early_operated=0,early_turns=0))
        row['founded']+=1
        row['operated']+=int(q['turns']>0)
        row['turns']+=q['turns']
        if q['founded']<=through:
            row['early']+=1
            row['early_operated']+=int(q['turns']>0)
            row['early_turns']+=q['turns']
    return mix


def local_customer(q, hosts, starts, turn):
    """Explain a missing neighbor without assuming another placement was legal."""
    nearby = [h for h in q['customers'] if h[2] in hosts]
    if any(h[3]=='true' for h in nearby):
        return 'local_or_neighbor_adjacent'
    if nearby:
        return 'adjacent_unfinished_or_pillaged'
    kind = 'DISTRICT_CSC_'+q['profile']+'_QUARTER'
    dates = {t for t,i,k in starts if t<=turn and i==q['plot'] and k==kind}
    if len(dates)!=1:
        return 'uncertain_origin'
    founded, = dates
    others = [t for t,i,k in starts if t<=turn and k in hosts]
    if any(t>founded for t in others):
        return 'elsewhere_later'
    if founded in others:
        return 'elsewhere_same_turn'
    return 'elsewhere_earlier' if others else 'no_local_start'


def outside_center(quarters, seats, mapping=None, starts=None, turn=None):
    """Which supplied Quarters can trade beyond a pre-existing City Center?

    Compare the same physical milestones for stock, Lite and Full, even when
    no placement offer was logged. Count a Quarter once at its best available
    stage. A Stage 4 opportunity needs working Specialty too. Keep this
    inventory separate from actual Service turns and research gates.
    """
    results = {}
    for q in quarters:
        if q['player'] not in seats or not q['ready']:
            continue
        counts = results.setdefault(q['profile'], Counter())
        counts['operational_quarter'] += 1
        working = {m[1] for m in q['materials'] if m[3]=='true'}
        if 'BASE' not in working:
            continue
        counts['working_base'] += 1
        if mapping and mapping.get(q['profile']):
            # A neighboring city can supply the actual customer. Only use
            # local founding history to explain a gap when none is adjacent.
            local = starts.get((q['player'],q['city']),())
            counts[local_customer(q,mapping[q['profile']],local,turn)] += 1
        # A map can contain several adjacent districts serving one stage.
        # Require a producer and buyer from the same stage on this Quarter.
        stages = {p[0] for p in q['producers'] if p[2]=='2'}
        hosts = [h for h in customer_coverage(q)['confirmed']
                 if h[2]!='DISTRICT_CITY_CENTER' and h[3]=='true']
        if hosts:
            counts['adjacent_host'] += 1
        available = [(h[1] in stages, h[4]=='2') for h in hosts
                     if h[1]!='4' or 'SPEC' in working]
        if not available:
            continue
        counts['supplied_host'] += 1
        if (True,True) in available:
            counts['buildings_ready'] += 1
        elif (True,False) in available and (False,True) in available:
            counts['either_side_can_close'] += 1
        elif (True,False) in available:
            counts['needs_customer'] += 1
        elif (False,True) in available:
            counts['needs_producer'] += 1
        else:
            counts['needs_both'] += 1
    return results


def city_samples(folder, seats, shared, starts, founders):
    """Measure exchange density where the controller actually counted cities.

    A rapidly expanding empire has fewer cities in the opening than at
    victory. Sample links and cities on the same every-25-turn censuses.
    Preserve counts for pooling before division. A city can host many links.
    """
    times = {t for t in shared if t>0 and t%25==0}
    if not times:
        return {}
    snapshots = service_durations((folder/'Lua.log').read_text(encoding='utf-8-sig',errors='replace'),
                                  min(shared),max(shared)+1)
    require(set(shared).issubset(snapshots['observed_turns']), 'Missing link readings for city census')
    cities = {}
    for t in sorted(times):
        counts = census(folder/f'full-census-{t}.json',t)['rows']
        cities[t] = sum(tag=='CITY' and int(row.split('\t',1)[0]) in seats for tag,row in counts)
    observed = Counter()
    for link in snapshots['chains']:
        if link['player'] in seats:
            observed[link['service']] += len(times.intersection(link['turns']))
    total = sum(observed.values())
    origins = source_cities(starts,founders,seats,snapshots['chains'],set(shared))
    return dict(cities=cities,city_observations=sum(cities.values()),links=total,origins=origins,
                non_storekeeper=total-observed[STOREKEEPER],
                bakers_tailors=sum(n for k,n in observed.items() if k.startswith(
                    ('BUILDING_CSC_BAKERS_','BUILDING_CSC_TAILORS_'))))


def handoff_timing(clean, common):
    """Keep the original sample, separating intervals ending at a handoff.

    The five-turn benchmark already excludes t=5n because it includes
    polling and restarting. The interval beginning one turn earlier
    still includes Civ returning control. Use this split only on these
    full games. A continuous replay has a different stopping schedule.
    """
    groups=defaultdict(list)
    for t in common:
        require(t%5!=0, 'Unexpected controller interval')
        groups['return' if t%5==4 else 'interior'].append(clean[t])
    return {k:dict(samples=len(v),mean=sum(v)/len(v),maximum=max(v)) for k,v in groups.items()}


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
        result[profile]['loading'] = summarize_loads(a.get('loading') for a in arms)
        for field in ('timing_by_50_turns','handoff_timing'):
            if not all(field in arm for arm in arms):
                continue
            # Use each band's own clean sample count. A map with many
            # popup exclusions in the late game contributes less there.
            bands=defaultdict(list)
            for arm in arms:
                for label,row in arm[field].items():
                    if row['samples']:
                        bands[label].append(row)
            times={}
            for label,rows in bands.items():
                n=sum(r['samples'] for r in rows)
                times[label]=dict(samples=n,mean=sum(r['mean']*r['samples'] for r in rows)/n,
                                  maximum=max(r['maximum'] for r in rows))
            require(sum(r['samples'] for r in times.values())==samples,'Timing bands differ from game coverage')
            result[profile][field]=times
            if field=='timing_by_50_turns':
                result[profile]['maximum_seconds']=max(r['maximum'] for r in times.values())
        if all('early_customers' in arm for arm in arms):
            early=Counter()
            for arm in arms:
                early.update({k:v for k,v in arm['early_customers'].items() if k!='per_opportunity'})
            n=early['opportunities']
            result[profile]['early_customers']=dict(early,per_opportunity=early['seller_turns']/n if n else None)
        if all(arm.get('city_samples') for arm in arms):
            n = sum(arm['city_samples']['city_observations'] for arm in arms)
            if n:
                # The number of counted cities is a weight, not a percent
                # of the total output or a per-city runtime estimate.
                result[profile]['per_100_cities'] = {
                    key:100*sum(arm['city_samples'][key] for arm in arms)/n
                    for key in ('links','non_storekeeper','bakers_tailors')}
    # A non-positive Full gain has no meaningful percentage target.
    # Retain the raw differences, including when Lite beats stock on time.
    if 'stock' in profiles and 'full' in profiles:
        for name in sorted(profiles-{'stock','full'}):
            current = result[name]
            delta, share = {}, {}
            for key in games[0]['profiles']['stock']['performance']:
                base = result['stock'][key]
                gain = result['full'][key]-base
                delta[key] = current[key]-base
                share[key] = delta[key]/gain if gain>0 else None
            current.update(added=delta,share=share)
    return result


def review_counts(path):
    """Count work performed, separately from requests coalesced by the scheduler."""
    counts=Counter()
    reasons=Counter()
    pending,previous = {},{}
    signals = defaultdict(list)
    repeat = defaultdict(Counter)
    # These traces describe the spatial offer. Supply guards and building
    # demand have independent lifetimes, so an unchanged offer alone cannot
    # establish that the whole review was expendable.
    spatial_tags = {'CSC_FLOOR_REVIEW','CSC_VOCAB_SITE','CSC_LITE_SITE_PRICE',
                    'CSC_LITE_EXCHANGE','CSC_LITE_CUSTOMER_INVESTMENT','CSC_LITE_NO_BASE',
                    'CSC_LIGHT_PLAN_SUPPLY','CSC_LITE_EXCHANGE_WITHHELD'}
    attached={}
    coastal=set()
    with (path/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            if '\t' not in line:
                continue
            tag,fields=line.rstrip('\r\n').split('\t',1)
            event=tag.rsplit(': ',1)[-1]
            if event in spatial_tags:
                _,pid,cid,detail=fields.split('\t',3)
                signals[pid,cid].append((event,detail))
            if event=='CSC_LITE_REVIEW_DUE':
                _,pid,cid,reason=fields.split('\t')
                reasons[reason]+=1
                pending[pid,cid]=reason
            elif event=='CSC_LITE_MODIFIER_CENSUS':
                turn,family,bound,active,owners,peak=fields.split('\t')
                attached.setdefault(turn,{})[family]=dict(bound=int(bound),active=int(active),
                    owners=int(owners),most_per_owner=int(peak))
            elif event=='CSC_LOCAL_CUE_REVIEW':
                counts['spatial']+=1
                turn,pid,cid,*_=fields.split('\t')
                key=pid,cid
                first=pending.pop(key,'ordinary')
                repeat[first]['surveys']+=1
                now=sorted(signals.pop(key,[]))
                if key in previous:
                    prior,then=previous[key]
                    if 0<int(turn)-prior<=3:
                        repeat[first]['within_three']+=1
                        if now==then:
                            repeat[first]['same_offer_within_three']+=1
                previous[key]=int(turn),now
            elif event=='CSC_LITE_EXTRA_REVIEW':
                counts['second_spatial']+=1
            elif event=='CSC_LITE_BUILDING_REVIEW':
                counts['buildings_only']+=1
                _,pid,cid=fields.split('\t')
                pending.pop((pid,cid),None)
            elif event=='CSC_LITE_SHARED_PRICE':
                counts['shared_prices']+=1
            elif event=='CSC_LITE_OFFSHORE':
                # This scan is shared by the city's missing land Quarters.
                # The census measures attachments retained across surveys.
                _,pid,cid,skipped=fields.split('\t')
                coastal.add((pid,cid))
                counts['offshore_surveys']+=1
                counts['offshore_cities']=len(coastal)
                counts['offshore_hexes']+=int(skipped)
            elif event in ('CSC_LITE_OPENING_RANK','CSC_LITE_FUTURE_TERRAIN'):
                # The locked-host trace is a subset of the general ranking.
                # A changed leader still has to get an encodable site cue.
                key='opening' if event=='CSC_LITE_OPENING_RANK' else 'locked_host'
                before,after=fields.split('\t')[4:6]
                counts[key+'_reviews']+=1
                if before!=after:
                    counts[key+'_reranks']+=1
            elif event=='CSC_LITE_SITE_PRICE':
                _,_,_,_,_,_,weight,confident=fields.split('\t')
                counts['patterns']+=1
                if confident=='true':
                    counts['precise']+=1
                if weight in ('6','18'):
                    counts['repriced']+=1
    return dict(counts,urgent_requests=dict(reasons),modifier_census=attached,
                spatial_by_first_event=dict(repeat))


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
        # A registered control can live beside its original frozen release.
        # Validate its own manifest and receipts against this game's start.
        # Never substitute an older observation for a failed new candidate.
        external = spec.get('matched_controls',{}).get(str(seed),{}).get(profile)
        study = root
        if external:
            require(not arm.exists(), 'Both a local and an archived control exist')
            study = Path(external)
            old = load(study/'study.json')
            require(all(old['pins'][k]==spec['pins'][k] for k in ('core_sha256','executable_sha256')),
                    'Game version differs from control')
            arm = study/str(seed)/arm.name
        ids = [spec['pins']['packages']['csc']['id']]
        if full:
            ids.append(spec['pins']['packages']['ce']['id'])
        verify_session(arm,ids)
        if lite:
            verify_game(study,arm,seed,profile,save)
        else:
            p = load(arm/'protocol.json')
            require(p['seed']==seed and p['shared_save']==save and p['turn']==250 and
                    p['mode']==('advanced' if full else 'stock') and not p.get('rhai5'),
                    'Unexpected benchmark protocol')
        require(load(arm/'source.json')==load(folder/'opening/source.json'), 'Different map or seats')
        paths[profile] = arm

    data = benchmark_results(list(paths.values()))
    # A previous arm may predate the tag export. Reuse its matched partner's
    # gameplay catalogue only within this seed and check every available copy.
    tags = base_catalogue(paths.values())
    mapping = customer_map(paths.values())
    clocks = {k:{int(t):s for t,s in load(path/'measured.json')['clean'].items()}
              for k,path in paths.items()}
    shared = sorted(set.intersection(*(set(c) for c in clocks.values())))
    require(len(shared)==data['common_popup_free_turns'], 'Timing scope mismatch')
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
        out.update(performance=measures(arm),endpoint=arm.get('endpoint_services'),loading=arm.get('loading'),
                   by_industry=series['by_industry'],
                   retention=series['cohorts'],supply_gaps=series['supply_service_gaps'],
                   base_bottlenecks=series['base_bottlenecks'],
                   additional_clears=series['additional_clears'],
                   handoff_timing=handoff_timing(clocks[profile],shared))
        seats = set(load(path/'source.json')['original_ai'])
        starts,founders = district_starts(path)
        out['city_samples'] = city_samples(path,seats,data['common_service_turns'],starts,founders)
        origins = out['city_samples'].get('origins')
        if origins:
            require(sum(r['turns'] for r in origins['quarters'])+origins['other_turns']
                    == out['performance']['total'], 'Unreconciled Service sources')
            out['foundation_mix']=foundation_mix(origins['quarters'])
        out['outside_center'] = {turn:outside_center(quarter_rows(sample),seats,mapping,starts,turn)
                                 for turn in (100,150,200,250)
                                 if (sample:=path/f'full-census-{turn}.json').is_file()}
        if tags:
            out['foundation_access'] = foundation_access(path,tags)
        if profile=='full':
            out['coverage'] = load(path/'full-coverage.json')
        elif profile!='stock':
            out['reviews'] = review_counts(path)
            all_cases = list(opportunities(path,min_reviews=1,shared_turns=set(data['common_service_turns'])))
            cases = [r for r in all_cases if r['repeat']]
            out['including_single_offers'] = totals(all_cases)
            out['early_buyer_conversion'] = early_conversion(all_cases)
            out['early_customers'] = early_customers(all_cases)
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
