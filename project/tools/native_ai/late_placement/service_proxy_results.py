"""Summarize matched Service turns, supply chains and observed player turn times."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import json
import re
from math import ceil
from pathlib import Path
from statistics import mean, median

from full_game_results import census, customer_coverage, quarter_rows
from later_stage_results import stage_census
from lightweight_results import compare, load, supplier_tile_state
from vocabulary_outcomes import read as site_reviews


STOREKEEPER = 'BUILDING_CSC_BAKERS_STAGE_2_SERVICE'


def timing(turns):
    ordered=sorted(seconds for _,seconds in turns)
    return dict(samples=len(ordered),mean=mean(ordered),median=median(ordered),
                p95=ordered[ceil(len(ordered)*.95)-1],maximum=ordered[-1],
                last_50_mean=mean(s for t,s in turns if t>=151))


def halfway(stock, lite, full):
    """Track 50/50 and 80/20 on the same observations, relative to stock."""
    def comparison(a,b,c,stretch,lower_is_better=False):
        midpoint=(a+c)/2
        stretch_target=a+stretch*(c-a)
        within=(lambda target:b<=target) if lower_is_better else (lambda target:b>=target)
        return dict(stock=a,lite=b,full=c,midpoint=midpoint,stretch_target=stretch_target,
                    meets_midpoint=within(midpoint),meets_stretch=within(stretch_target),
                    incremental_share=(b-a)/(c-a) if c>a else None)
    arms=(stock,lite,full)
    return dict(all_service_turns=comparison(*(sum(r['service_turns'].values()) for r in arms),stretch=.8),
                non_storekeeper_service_turns=comparison(*(sum(turns for service,turns in r['service_turns'].items()
                    if service != STOREKEEPER) for r in arms),stretch=.8),
                ordinary_service_turns=comparison(*(r['ordinary_service_turns'] for r in arms),stretch=.8),
                mean_seconds=comparison(*(r['timing']['mean'] for r in arms),stretch=.2,lower_is_better=True))


def chain_funnel(path, seats):
    """Count each functioning Quarter once per stage at this census date.

    These nested counts locate the next physical investment. Both buildings
    must be operational for the last gate. The per-turn Service observer
    separately measures whether that investment actually paid off.
    """
    result = {}
    for quarter in quarter_rows(path):
        if quarter['player'] not in seats or not quarter['ready']:
            continue
        deposits = [m for m in quarter['materials'] if m[1] == 'BASE']
        specialty = [m for m in quarter['materials'] if m[1] == 'SPEC']
        for stage in ('2', '3', '4'):
            key = quarter['profile'] + '_' + stage
            counts = result.setdefault(key, Counter())
            counts['quarters'] += 1
            if not deposits:
                continue
            counts['base'] += 1
            if stage == '4':
                if not specialty:
                    continue
                counts['both_material_classes'] += 1
            # Each ordinary building can still be constructed in its mapped
            # district. A completed Wonder plot can only host its actual Wonder.
            hosts = [h for h in quarter['customers'] if h[1] == stage and h[3] == 'true'
                     and (h[2] != 'DISTRICT_WONDER' or h[4] != '0')]
            if not hosts:
                continue
            counts['base_and_host'] += 1
            if not any(d[3] == 'true' for d in deposits):
                continue
            counts['working_base_and_host'] += 1
            if stage == '4':
                if not any(d[3] == 'true' for d in specialty):
                    continue
                counts['working_both_material_classes_and_host'] += 1
            producer = any(p[0] == stage and p[2] == '2' for p in quarter['producers'])
            customer = any(h[4] == '2' for h in hosts)
            if producer and customer:
                counts['both_buildings'] += 1
            elif producer:
                counts['producer_only'] += 1
            elif customer:
                counts['customer_only'] += 1
            else:
                counts['neither_building'] += 1
    return result


def customer_placement_orders(folder, endpoint):
    """Use Quarter foundation rings to classify later observed customer plots."""
    seats = set(load(folder/'source.json')['original_ai'])
    districts = {}
    foundations = {}
    neighbors = {}
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_QUARTER_WATCH_' not in line:
                continue
            event, _, tail = line.split('CSC_QUARTER_WATCH_',1)[1].partition('\t')
            if event not in ('DISTRICT_INDEX','SITE','NEIGHBOR'):
                continue
            fields = dict(v.split('=',1) for v in tail.strip().split('\t') if '=' in v)
            if event=='DISTRICT_INDEX':
                districts[int(fields['index'])] = fields['districtType']
            elif fields['event']=='foundation':
                plot, turn = fields['plot'], int(fields['turn'])
                if event=='SITE':
                    key = (int(fields['player']),plot)
                    foundations[key] = min(turn,foundations.get(key,turn))
                else:
                    neighbors[turn,plot,fields['neighbor']] = (int(fields['owner']), int(fields['district']))
    links = defaultdict(set)
    for path in folder.glob('full-census-*.json'):
        sample = int(path.stem.rsplit('-',1)[1])
        if sample>endpoint:
            continue
        for quarter in quarter_rows(path):
            player, plot = quarter['player'],str(quarter['plot'])
            if player not in seats or not quarter['ready']:
                continue
            foundation = foundations.get((player,plot))
            coverage = customer_coverage(quarter)
            for host,_,district,_,_ in coverage['confirmed']:
                if district=='DISTRICT_CITY_CENTER' or host not in coverage['complete']:
                    continue
                before = neighbors.get((foundation,plot,host))
                if before is None:
                    order = 'unresolved'
                elif before[0]==player and districts.get(before[1])==district:
                    order = 'customer_first'
                elif before[1]<0:
                    order = 'quarter_first'
                else:
                    order = 'unresolved'
                links[quarter['profile'],plot,district,host].add(order)
    counts = defaultdict(Counter)
    for (_,_,kind,_),orders in links.items():
        # A capture can introduce an unknown owner history. Keep any known
        # original observation and distinguish conflicting rebuilds.
        known = orders-{'unresolved'}
        order = next(iter(known)) if len(known)==1 else 'unresolved'
        counts[kind][order] += 1
    return dict(counts)


def decisions(folder):
    seats=set(load(folder/'source.json')['original_ai'])
    contracts=defaultdict(set)
    city_seats=defaultdict(lambda:defaultdict(set))
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
        for row in csv.reader(stream,skipinitialspace=True):
            if len(row)<7 or not row[0].isdigit() or not row[1].isdigit():
                continue
            city_seats[row[2]][int(row[0])].add(int(row[1]))
            if int(row[1]) not in seats or row[6]!='UNIT_BUILDER':
                continue
            if row[5] in ('SUBMITTED','COMPLETED'):
                contracts[row[5]].add((row[1],row[4]))
    result={'builder_contracts_'+state.lower():len(ids) for state,ids in contracts.items()}
    # Production rows carry a city name. Resolve ownership using the most
    # recent same-city native build record; leave ambiguous transfer turns
    # unattributed. Contract completion can also use a pre-existing worker.
    owner_turns={city:sorted(history) for city,history in city_seats.items()}
    queues=defaultdict(list)
    with (folder/'City_BuildQueue.csv').open(encoding='utf-8-sig',errors='replace') as stream:
        for row in csv.reader(stream,skipinitialspace=True):
            if len(row)>=7 and row[0].isdigit():
                queues[row[1]].append(row)
    finished=unassigned=0
    for city,rows in queues.items():
        turns=owner_turns.get(city,[])
        for i,row in enumerate(rows):
            if row[3]!='UNIT_BUILDER' or float(row[4])<float(row[5]):
                continue
            # The CSV rounds progress to one decimal. A later continuation
            # of the very same build disambiguates a displayed near-finish.
            if i+1<len(rows):
                after=rows[i+1]
                if after[3]==row[3] and float(after[4])>float(row[4]) and after[5]==row[5]:
                    continue
            j=bisect_right(turns,int(row[0]))-1
            owners=city_seats[city][turns[j]] if j>=0 else set()
            if len(owners)!=1:
                unassigned+=1
            elif owners<=seats:
                finished+=1
    result['builder_queue_completions']=finished
    result['builder_queue_unassigned']=unassigned
    return result


def planned_supply(folder):
    """Count continuous plans exposing a sole deposit and its observed harvest."""
    current={}
    episodes=[]
    for line in (folder/'Lua.log').read_text(encoding='utf-8-sig',errors='replace').splitlines():
        if 'CSC_LIGHT_PLAN_SUPPLY\t' in line:
            t,p,c,q,site,base,spec=line.split('CSC_LIGHT_PLAN_SUPPLY\t',1)[1].split()
            for kind,deposit in [('base',base),('spec',spec)]:
                key=(p,c,q,kind)
                previous=current.get(key)
                if previous and previous['identity']==(site,deposit):
                    continue
                current.pop(key,None)
                if deposit!='-1':
                    row=dict(identity=(site,deposit),player=p,kind=kind,turn=int(t),harvest=False)
                    current[key]=row
                    episodes.append(row)
        elif 'CSC_FLOOR_REVIEW\t' in line:
            t,p,c,q,_,_,_,site,_=line.split('CSC_FLOOR_REVIEW\t',1)[1].split()
            if site=='-1':
                for kind in ('base','spec'):
                    current.pop((p,c,q,kind),None)
        elif 'CSC_QUARTER_WATCH_HARVEST\t' in line:
            fields=dict(s.split('=',1) for s in line.split('CSC_QUARTER_WATCH_HARVEST\t',1)[1].split())
            for row in current.values():
                if row['player']==fields['player'] and row['identity'][1]==fields['plot']:
                    row['harvest']=True
        elif 'CSC_QUARTER_WATCH_SITE\t' in line:
            fields=dict(s.split('=',1) for s in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split() if '=' in s)
            if fields['event']=='foundation':
                for kind in ('base','spec'):
                    current.pop((fields['player'],fields['city'],fields['quarterType'],kind),None)
    return {kind:dict(episodes=sum(r['kind']==kind for r in episodes),
                       harvested=sum(r['kind']==kind and r['harvest'] for r in episodes))
            for kind in ('base','spec')}


def base_loss_cohort(folder, *, through=None):
    """Follow each originally supplied foundation under its founding owner."""
    source = load(folder/'source.json')
    seats = set(source['original_ai'])
    protocol = load(folder/'protocol.json')
    endpoint = protocol['turn']
    width = source['map_signature'][0] if protocol.get('rhai5') else None
    direct_placements = set()
    relocations = {}
    if through is not None:
        if not 0 < through <= endpoint:
            raise ValueError(f'Base loss comparison turn {through} outside the run window')
        endpoint = through
    # A released footprint can receive another district ID in the same game.
    # The supplier watcher reports the plot, while Service links identify
    # the producer. Keep previous attempts when the occupant changes.
    occupant={}
    at_foundation={}
    harvests={}
    lost_to_harvest=set()
    district_clearance=set()
    district_types={}
    links=defaultdict(set)
    losses={}
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if width and 'RH_m028:' in line and 'K243 T' in line:
                # RHAI5 prints these coordinates after founding the district.
                # The CSC supplier observer can see the change on its next turn.
                match = re.search(r'K243 T(\d+) P(\d+) \S+ (DISTRICT_\w+)~00c~(\d+),(\d+)~',line)
                if match:
                    stamp, player, district, x, y = match.groups()
                    direct_placements.add((int(stamp),int(player),int(y)*width+int(x),district))
            elif width and 'RH_m028:' in line and ') -> (' in line:
                # Workshop can move an earlier, unstarted foundation onto
                # this supplier. K243 belongs to the original site. Record
                # the successful MoveTo separately, using the destination
                # coordinates, and never count K228 failures or previews.
                moved = re.search(
                    r'(K230|K238|K246|K247) T(\d+) P(\d+) (\S+) (DISTRICT_\w+)'
                    r'(?:~1bn~| \()(\d+),(\d+)\) -> \((\d+),(\d+)~',line)
                if moved:
                    tag,stamp,player,city,district,x0,y0,x,y=moved.groups()
                    relocations[int(stamp),int(player),int(y)*width+int(x),district]=dict(
                        event=tag,turn=int(stamp),city=city,from_plot=int(y0)*width+int(x0))
            elif 'CSC_MILESTONE_SERVICE_LINK\t' in line:
                turn,player,_,_,_,producer,_=line.split('CSC_MILESTONE_SERVICE_LINK\t',1)[1].split()
                if int(turn) <= endpoint:
                    links[int(player),producer].add(int(turn))
            elif 'CSC_QUARTER_WATCH_' in line:
                event,_,tail=line.split('CSC_QUARTER_WATCH_',1)[1].partition('\t')
                if event not in ('DISTRICT_INDEX','SITE','HARVEST','SUPPLIER_LOSS'):
                    continue
                row=dict(s.split('=',1) for s in tail.strip().split('\t') if '=' in s)
                if event=='DISTRICT_INDEX':
                    district_types[int(row['index'])]=row['districtType']
                    continue
                pid,turn=int(row['player']),int(row['turn'])
                if pid not in seats or turn>endpoint:
                    continue
                if event=='SITE':
                    key=pid,row['plot'],row['districtID']
                    occupant[pid,row['plot']]=key
                    if row['event']=='foundation' and int(row['base'])>0:
                        at_foundation.setdefault(key, (turn, int(row['base']), row['quarterType'],
                                                      int(row['baseWorking']) if 'baseWorking' in row else None))
                elif event=='HARVEST':
                    harvests[pid,row['plot']]=(turn,int(row.get('unit',-1)))
                elif event=='SUPPLIER_LOSS' and row['class']=='base' and row['lastDeposit']=='true':
                    key=occupant.get((pid,row['quarter']))
                    if key not in at_foundation or key in losses:
                        continue
                    cause=supplier_tile_state(row)
                    if cause=='district_on_tile':
                        cause=district_types.get(int(row['district']),cause)
                        # The end-of-turn occupant can mask a Builder job.
                        # Preserve both observations without counting the
                        # same plot three times for three adjacent Quarters.
                        stamp,unit=harvests.get((pid,row['supplier']),(None,None))
                        if stamp in (turn-1,turn):
                            district_clearance.add((pid,int(row['supplier']),stamp,unit))
                    elif cause=='resource_changed_or_removed':
                        stamp,unit=harvests.get((pid,row['supplier']),(None,None))
                        if stamp in (turn-1,turn):
                            cause='confirmed_harvest'
                            lost_to_harvest.add((pid,int(row['supplier']),stamp,unit))
                    # The post-placement improvement is gone. Use the
                    # watcher's previous working state to identify losses a
                    # higher intact-improvement valuation could have reached.
                    losses[key]=(turn,cause,int(row['supplier']),row['lastWorking']=='true')
    # One construction or harvest can remove the same supplier for
    # several Quarters. Count the affected foundations and physical plot
    # losses separately, and distinguish operating chains from prospects.
    cases=[]
    collisions=defaultdict(set)
    for (pid,plot,producer),(turn,cause,supplier,working) in sorted(losses.items()):
        service_turns=links[pid,producer]
        cases.append(dict(player=pid,quarter_plot=int(plot),producer_id=producer,supplier_plot=supplier,turn=turn,
                          cause=cause,working_input=working,previously_active=any(t<turn for t in service_turns),
                          active_previous_turn=turn-1 in service_turns))
        if width and cause.startswith('DISTRICT_'):
            # Keep the actual placement turn, including across turn boundaries.
            # An absent receipt leaves the placing system unidentified.
            cases[-1]['rhai5_direct_placement_turn'] = next((stamp for stamp in (turn,turn-1)
                if (stamp,pid,supplier,cause) in direct_placements),None)
            for stamp in (turn,turn-1):
                move=relocations.get((stamp,pid,supplier,cause))
                if move is not None:
                    cases[-1]['rhai5_relocation']=move
                    break
        collisions[cause].add((turn,supplier))
    # Compare a common period after foundation. Later cities would otherwise
    # appear better protected simply because the game ended before they
    # faced later district and Builder decisions. Count each producer once
    # even when several customers or Services were active on the same turn.
    exposure = defaultdict(Counter)
    readiness = defaultdict(Counter)
    for (pid,plot,producer), (start, base, district, working) in at_foundation.items():
        if start + 99 > endpoint:
            continue
        key = district + ('_multiple_base' if base > 1 else '_single_base')
        loss = losses.get((pid,plot,producer))
        lost = loss is not None and start <= loss[0] < start+100
        operating = sum(start <= t < start+100 for t in links[pid,producer])
        initial = ('multiple' if base > 1 else 'unknown' if working is None
                   else 'working' if working else 'nonworking')
        counts = dict(foundations=1, lost_last_base=int(lost),
                      opened_service=int(operating > 0), turns_with_service=operating)
        exposure[key].update(counts)
        readiness[district + '_' + initial].update(
            counts, harvested=int(lost and loss[1]=='confirmed_harvest'))
    from ai_lite_harvest_records import harvest_jobs
    return dict(supplied_foundations=len(at_foundation),first_losses=len(losses),
                harvest_jobs=harvest_jobs(folder/'supplier-AI_Behavior_Trees.csv',
                                          source['map_signature'][0],lost_to_harvest),
                harvests_at_district_losses=harvest_jobs(folder/'supplier-AI_Behavior_Trees.csv',
                                                          source['map_signature'][0],district_clearance),
                previously_active=sum(case['previously_active'] for case in cases),
                first_100_turns_by_initial_supply=dict(exposure),
                first_100_turns_by_readiness=dict(readiness),
                first_loss_cause=dict(Counter(case['cause'] for case in cases)),
                first_loss_from_working_base=dict(Counter(case['cause'] for case in cases if case['working_input'])),
                distinct_supplier_losses={cause:len(plots) for cause,plots in collisions.items()},
                first_loss_cases=cases)


def supply_guard_outcome(folder):
    """Report stock deductions separately from the supplier losses they aim to prevent."""
    switches=Counter()
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_LITE_SUPPLY_GUARD\t' in line:
                _,_,_,district,_=line.split('CSC_LITE_SUPPLY_GUARD\t',1)[1].split()
                switches[district]+=1
    path=folder/'supply-gates.json'
    comparisons=load(path)['cases'] if path.is_file() else []
    differences=Counter()
    for case in comparisons:
        if case['state']=='restored':
            for value in case['sites'].values():
                differences[value['active']-value['neutral']]+=1
    return dict(switches=sum(switches.values()),by_district=dict(switches),
                sampled_site_changes=dict(differences),
                failed_endpoint_previews=[case for case in comparisons if case['state']=='failed'])


def producer_review_delay(folder, producers, city_names, native_owners, seats, review_dates):
    """Compare first physical production on a Stage 2 producer to the next city scan."""
    identities = defaultdict(set)
    for identity, names in city_names.items():
        for name in names:
            identities[name].add(identity)
    starts = {}
    with (folder / 'City_BuildQueue.csv').open(encoding='utf-8-sig', errors='replace') as stream:
        for row in csv.reader(stream, skipinitialspace=True):
            if len(row) < 7 or not row[0].isdigit():
                continue
            turn, name, item = int(row[0]), row[1], row[3]
            if item not in producers or len(identities[name]) != 1:
                continue
            pid, cid = next(iter(identities[name]))
            # The physical queue has no owner ID. Exclude ambiguous names
            # and cities contested across owners in the native choice log.
            if pid not in seats or native_owners[name] != {pid}:
                continue
            key = pid, cid, item
            if key not in starts or turn < starts[key]['production']:
                dates = sorted(set(review_dates[pid, cid]))
                pos = bisect_left(dates, turn)
                starts[key] = dict(city=name, building=item, production=turn,
                                   next_review=dates[pos] if pos < len(dates) else None)
    # A queue row includes first construction, repair and resumed work. Use
    # the earliest physical investment observed in that city/building; only a
    # dedicated queue event can establish the precise nomination timestamp.
    return sorted(starts.values(), key=lambda row: (row['production'],row['city'],row['building']))


def customer_followthrough(folder):
    """Join city clue windows to later physical customer districts at that exact plot."""
    opening = load(folder / 'source.json')
    seats = set(opening['original_ai'])
    width = opening['map_signature'][0]
    first_hint = {}
    windows = Counter()
    strength_windows = Counter()
    queries = set()
    city_names = defaultdict(set)
    reviews = defaultdict(dict)
    priorities = {}
    founded = defaultdict(dict)
    protection_registered = False
    protection_activations = Counter()
    wakes, waits, pending = Counter(), Counter(), {}
    extra_reviews = 0
    review_dates = defaultdict(list)
    pass_micros = Counter()
    with (folder / 'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if 'CSC_LITE_REVIEW_DUE\t' in line:
                turn, pid, cid, reason = line.split('CSC_LITE_REVIEW_DUE\t', 1)[1].split()
                if int(pid) in seats:
                    wakes[reason] += 1
                    pending.setdefault((int(pid), int(cid)), int(turn))
            elif 'CSC_LITE_EXTRA_REVIEW\t' in line:
                _, pid, _, _ = line.split('CSC_LITE_EXTRA_REVIEW\t',1)[1].split()
                if int(pid) in seats:
                    extra_reviews += 1
            elif 'CSC_LOCAL_CUE_LUA_MICROS\t' in line:
                t, micros = map(int, line.split('CSC_LOCAL_CUE_LUA_MICROS\t', 1)[1].split())
                if t >= 2:
                    pass_micros[t] += micros
            elif 'CSC_LITE_SUPPLY_READY\t' in line:
                rules, districts = map(int, line.split('CSC_LITE_SUPPLY_READY\t', 1)[1].split())
                protection_registered = rules > 0 and districts > 0
            elif 'CSC_LITE_SUPPLY_GUARD\t' in line:
                _, pid, _, district, _ = line.split('CSC_LITE_SUPPLY_GUARD\t', 1)[1].split()
                if int(pid) in seats:
                    protection_activations[district] += 1
            elif 'CSC_QUARTER_WATCH_SITE\t' in line:
                tail = line.split('CSC_QUARTER_WATCH_SITE\t', 1)[1].strip()
                fields = dict(s.split('=', 1) for s in tail.split('\t') if '=' in s)
                if fields['event'] == 'foundation':
                    founded[int(fields['player']), int(fields['city'])][int(fields['plot'])] = int(fields['turn'])
            elif 'CSC_LIGHT_CUSTOMER\t' in line:
                turn, pid, cid, host, plot, clue, priority = line.split('CSC_LIGHT_CUSTOMER\t', 1)[1].split()
                if int(pid) in seats:
                    key = (int(pid), int(cid), host, int(plot))
                    first_hint.setdefault(key, int(turn))
                    reviews[key[:2]][int(turn)] = (host, int(plot))
                    priorities[key[:2], int(turn)] = int(priority)
                    windows[host] += 1
                    strength_windows[int(clue.rsplit('_PLUS_', 1)[1]) if '_PLUS_' in clue else 1] += 1
            elif 'CSC_LOCAL_CUE_REVIEW\t' in line:
                turn, pid, cid, _, _ = map(int, line.split('CSC_LOCAL_CUE_REVIEW\t', 1)[1].split())
                # The review completion follows its optional positive clue.
                # A blank review withdraws the earlier recommendation.
                reviews[pid, cid].setdefault(turn, None)
                if pid in seats:
                    review_dates[pid, cid].append(turn)
                    due = pending.pop((pid, cid), None)
                    if due is not None:
                        waits[turn - due] += 1
            elif 'CSC_VOCAB_SITE\t' in line:
                _, pid, cid, name, *_ = line.split('CSC_VOCAB_SITE\t', 1)[1].split()
                city_names[int(pid), int(cid)].add(name)
            elif 'CSC_LIGHT_STRATEGY_QUERY\t' in line:
                turn, pid, item = line.split('CSC_LIGHT_STRATEGY_QUERY\t', 1)[1].split()
                if int(pid) in seats:
                    queries.add((int(turn), int(pid), item))

    # Census rows identify the two physical plots and their owner. The same
    # customer can border several Quarters. Count it once. A clue could also
    # precede both districts: the first observed pair need not be its foundation turn.
    observed = set()
    completed = set()
    physical_hosts = defaultdict(dict)
    # The census names the owner of the Quarter. A neighboring customer
    # can belong to a different city of that player, so match by player and plot.
    first_physical = {}
    for (pid, _, host, plot), turn in first_hint.items():
        key = (pid, host, plot)
        first_physical[key] = min(turn, first_physical.get(key, turn))
    stage_two_producers = set()
    for path in folder.glob('full-census-*.json'):
        turn = int(path.stem.rsplit('-', 1)[1])
        for quarter in quarter_rows(path):
            stage_two_producers.update(item for stage, item, _ in quarter['producers'] if stage == '2')
            for plot, host, complete, _ in quarter['customer_hosts']:
                dates = physical_hosts[quarter['player'], quarter['city'], quarter['plot'], host]
                first_seen, first_complete = dates.get(int(plot), (turn, None))
                if complete == 'true':
                    first_complete = turn if first_complete is None else min(turn, first_complete)
                dates[int(plot)] = min(turn, first_seen), first_complete
                key = (quarter['player'], host, int(plot))
                if key in first_physical and first_physical[key] <= turn:
                    observed.add(key)
                    if complete == 'true':
                        completed.add(key)
    # CityBuild records the district type and city name, but omits the plot.
    # Count how often the game proposed this investment while this site was
    # the latest recommendation. Native submission and Lua review can share
    # a turn, so use the latest review through that turn for this comparison.
    bids = defaultdict(set)
    choices = defaultdict(set)
    native_owners = defaultdict(set)
    with (folder / 'AI_CityBuild.csv').open(encoding='utf-8-sig', errors='replace') as stream:
        for row in csv.reader(stream, skipinitialspace=True):
            if len(row) > 5 and row[0].isdigit() and row[1].isdigit():
                native_owners[row[2]].add(int(row[1]))
            if len(row) > 8 and row[5] == 'SUBMITTED' and row[8].startswith('DISTRICT_'):
                bids[int(row[1]), row[2], row[8]].add(int(row[0]))
            elif len(row) > 6 and row[5].startswith('DISTRICT_') and row[0].isdigit() and row[1].isdigit():
                choices[int(row[1]), row[2], row[5]].add(int(row[0]))
    cases = Counter()
    selected = Counter()
    paired_outcomes = []
    for (pid, cid, host, plot), first in first_hint.items():
        names = city_names[pid, cid]
        if len(names) != 1:
            cases['unresolved_city'] += 1
            selected['unresolved_city'] += 1
            continue
        key = pid, next(iter(names)), host
        history = reviews[pid, cid]
        turns = sorted(history)

        def active_reviews(dates):
            for t in sorted(dates):
                if t >= first:
                    reviewed = turns[bisect_right(turns, t) - 1]
                    if history[reviewed] == (host, plot):
                        yield t, reviewed

        # A standing contract can be selected after a new site clue, even
        # when the city never submits another contract for this district.
        if any(active_reviews(choices[key])):
            selected['latest_at_selection'] += 1
        elif any(t >= first for t in choices[key]):
            selected['superseded_by_selection'] += 1
        else:
            selected['no_later_selection'] += 1
        if not any(t >= first for t in bids[key]):
            cases['no_later_submission'] += 1
            continue
        matching = list(active_reviews(bids[key]))
        coincided = bool(matching)
        category = 'latest_at_submission' if coincided else 'superseded_by_submission'
        cases[category] += 1
        for submission, reviewed in matching:
            if priorities[(pid, cid), reviewed] < 5:
                continue
            # The native request omits its plot. Ask whether a completed host
            # appeared beside the same already-founded Quarter on *any* tile.
            # Physical geometry suffices even for a host built by another city.
            partners = []
            for q, foundation_turn in founded[pid, cid].items():
                if foundation_turn > reviewed or not adjacent_on_continents(q, plot, width):
                    continue
                for actual, (seen, finished) in sorted(physical_hosts[pid, cid, q, host].items()):
                    if seen >= reviewed and finished is not None:
                        partners.append(dict(quarter=q, actual=actual, first_census=seen, completed_census=finished))
            paired_outcomes.append(dict(player=pid, city=next(iter(names)), district=host, target=plot,
                                        review=reviewed, submission=submission, completed_partners=partners))
            break
    gaps = [b-a for dates in review_dates.values() for a,b in zip(dates,dates[1:])]
    # Civ rounds this callback's clock to whole seconds. Summing over many
    # turns gives a rough cost for the main Lua pass. Popup-free elapsed
    # turns remain the budget and include work outside that callback.
    player_turns = Counter((pid,t) for (pid,_),dates in review_dates.items() for t in dates)
    cadence = dict(reviews=sum(map(len,review_dates.values())), gaps=dict(Counter(gaps)),
                   extra_reviews=extra_reviews, max_scans_per_player_turn=max(player_turns.values(),default=0),
                   early_reasons=dict(wakes), turns_from_first_wake_to_review=dict(waits),
                   pending_at_endpoint=len(pending), timed_turns=len(pass_micros),
                   main_lua_pass_total_seconds=sum(pass_micros.values())/1e6)
    cadence['stage_two_production_to_review'] = producer_review_delay(
        folder, stage_two_producers, city_names, native_owners, seats, review_dates)
    return dict(review_cadence=cadence, review_windows=dict(windows), dynamic_units_by_review=dict(strength_windows), city_site_submission_cases=dict(cases),
                city_site_selection_cases=dict(selected),
                founded_quarter_submission_outcomes=paired_outcomes,
                protection_registered=protection_registered, protection_activations=dict(protection_activations),
                nominated_sites=dict(Counter(host for _, host, _ in first_physical)),
                later_observed_paired=dict(Counter(host for _, host, _ in observed)),
                later_observed_completed=dict(Counter(host for _, host, _ in completed)),
                positive_strategy_player_turns=dict(Counter(item for _, _, item in queries)))


def adjacent_on_continents(first, second, width):
    """Civ's odd-row map coordinates with horizontal wrap on the benchmark maps."""
    y, x = divmod(first, width)
    v, u = divmod(second, width)
    dr = y-v
    if abs(dr) > 1:
        return False
    dq = x-y//2-u+v//2
    return any(max(abs(d), abs(dr), abs(d+dr)) == 1 for d in (dq-width, dq, dq+width))


def summarize(root, lite_arm='proxy-t200'):
    arms=['stock-t200',lite_arm,'full-t200']
    seeds=load(root/'study.json')['seeds']
    matches={}
    totals=defaultdict(Counter)
    pooled_turns=defaultdict(list)
    pooled_counts=defaultdict(Counter)
    catalogue=None
    excluded=None
    for seed in seeds:
        folders=[root/str(seed)/a for a in arms]
        if not all((p/'measured.json').is_file() for p in folders):
            continue
        matched=compare(folders)
        native=load(folders[1]/'stock-controls.json')
        types=set(native['service_types'])
        exceptional=set(native['wonder_services'])|{'BUILDING_CSC_TAILORS_STAGE_2_SERVICE'}
        if catalogue is not None and (types!=catalogue or exceptional!=excluded):
            raise ValueError('Seeds loaded different Service catalogues')
        catalogue,excluded=types,exceptional
        clocks={p.name:{int(k):v for k,v in load(p/'measured.json')['clean'].items()} for p in folders}
        common=sorted(set.intersection(*(set(c) for c in clocks.values())))
        if len(common)!=matched['common_popup_free_turns']:
            raise ValueError('Timing samples differ from the matched comparison')
        for arm,r in matched['arms'].items():
            values=[(t,clocks[arm][t]) for t in common]
            pooled_turns[arm].extend(values)
            r['timing']=timing(values)
            if set(r['services'])-catalogue:
                raise ValueError('An observed Service has no catalogue entry')
            by_type={s:r['services'].get(s,{}).get('active_chain_turns',0) for s in sorted(types)}
            r['service_turns']=by_type
            r['ordinary_service_turns']=sum(n for s,n in by_type.items() if s not in excluded)
            totals[arm].update(by_type)
            counts=dict(weak_foundations=r['no_usable_owned_base_at_foundation'])
            counts['service_interruptions']=sum(r['service_interruptions'].values())
            counts['service_resumptions']=sum(r['service_resumptions'].values())
            for family,placement in r['placement_by_quarter'].items():
                counts[family+'_founded']=placement['founded']
                counts[family+'_supplied_at_foundation']=placement['owned_base']
            for family,q in r['quarters'].items():
                for metric in ('complete','working_base','mapped_customer','working_base_and_customer','stage2_chain_physical'):
                    counts[family+'_'+metric]=q[metric]
            # The census can identify the actual operating buildings and
            # their adjacency before an unlock or a missing material gates the
            # Service. Keep the building pairs separate from active link-turns.
            physical=stage_census(census(root/str(seed)/arm/'full-census-200.json',200)['rows'])
            for family,details in physical.items():
                for stage in details['stages']:
                    for metric in ('working_producers','working_customer_hosts','physical_exchange_pairs'):
                        counts[f"{family}_stage{stage['stage']}_{metric}"]=stage[metric]
            for key,n in (r['last_supplier_losses'] or {}).items():
                counts['last_supplier_losses_'+key]=n
            counts.update(decisions(root/str(seed)/arm))
            r['counts']=counts
            r['base_loss_cohort']=base_loss_cohort(root/str(seed)/arm)
            seats=set(load(root/str(seed)/arm/'source.json')['original_ai'])
            r['stage_funnel']={t:chain_funnel(root/str(seed)/arm/f'full-census-{t}.json',seats)
                               for t in (50,100,150,200)}
            pooled_counts[arm].update(counts)
            if arm==lite_arm:
                r['planned_sole_suppliers']=planned_supply(root/str(seed)/arm)
                r['customer_followthrough']=customer_followthrough(root/str(seed)/arm)
                if native.get('supply_guard_rules'):
                    r['supply_guard']=supply_guard_outcome(root/str(seed)/arm)
                reviews=site_reviews(root/str(seed)/arm)
                targeted=[f for f in reviews['foundations'] if 'target' in f]
                r['active_target_foundations']=dict(total=len(targeted),exact=reviews['exact_foundations'],
                    different_site_with_base=sum(e['plot']!=e['target'] and e['base']>0 for e in targeted))
        matched['halfway']=halfway(*(matched['arms'][a] for a in arms))
        matches[seed]=matched
    pooled={a:dict(services=dict(totals[a]),counts=dict(pooled_counts[a]),ordinary_service_turns=sum(
        n for s,n in totals[a].items() if s not in excluded),timing=timing(pooled_turns[a]))
        for a in totals}
    pooled_comparison=halfway(*(dict(pooled[a],service_turns=pooled[a]['services']) for a in arms)) if matches else None
    return dict(seeds_requested=seeds,matched_seeds=list(matches),by_seed=matches,pooled=pooled,
                pooled_halfway=pooled_comparison)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--lite-arm',default='proxy-t200',help='AI Lite arm recorded beside the same stock and AI Full openings')
    args=parser.parse_args()
    print(json.dumps(summarize(args.root,args.lite_arm),indent=2))
