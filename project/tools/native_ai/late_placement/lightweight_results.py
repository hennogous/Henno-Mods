"""Compare physical CSC chains, active Service links and elapsed turn time on one seed."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from statistics import mean, median

from full_game_results import economy, quarter_rows, summarize


# RHAI5 v5.32 logs this record after its Lua planner has placed a district.
# Its coordinates and CSC's plot index use the same zero-based map grid.
RHAI5_FOUNDATION = re.compile(
    r'RH_m028: .*?K243 T(\d+) P(\d+) .*? (DISTRICT_CSC_\w+_QUARTER)~00c~(\d+),(\d+)~')


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def supplier_tile_state(row):
    """Physical state after a loss; the boundary observer cannot name a Builder operation."""
    if int(row['ownerAfter']) != int(row['player']):
        return 'ownership_changed'
    if int(row['district']) >= 0:
        return 'district_on_tile'
    if row['resourceAfter'] != row['resource']:
        return 'resource_changed_or_removed'
    if row['pillaged'] == 'true':
        return 'improvement_pillaged'
    if int(row['improvementAfter']) < 0:
        return 'resource_still_there_without_improvement'
    return 'resource_and_improvement_still_there'


def read_arm(folder, through=None):
    protocol = load(folder/'protocol.json')
    turn = protocol['turn'] if through is None else through
    if not 0 < turn <= protocol['turn']:
        raise ValueError(f'Comparison turn {turn} outside the run window')
    census = folder/f'full-census-{turn}.json'
    endpoint = summarize(census)
    result = {}
    profiles = {}
    # A Builder works a physical plot once even when it supplies two nearby
    # Quarters. Deduplicate within each Quarter family and material class.
    deposits = defaultdict(set)
    working_plots = defaultdict(set)
    for quarter in quarter_rows(census):
        if quarter['complete']:
            for plot,kind,_,working in quarter['materials']:
                key=(quarter['profile'],kind)
                deposits[key].add(plot)
                if working=='true':
                    working_plots[key].add(plot)
    for path in sorted(folder.glob('full-census-*.json')):
        if int(path.stem.rsplit('-',1)[1]) > turn:
            continue
        for quarter in quarter_rows(path):
            profiles[quarter['plot']] = quarter['profile']
    for profile, totals in endpoint.items():
        complete = totals['complete']
        supplied = totals['base_improved_customer_any']
        result[profile] = dict(complete=complete, working_base_and_customer=supplied,
            share=supplied/complete if complete else None, no_base=complete-totals['base'],
            working_base=totals['base_improved'], both_materials=totals['both'],
            mapped_customer=totals['customer_any_completed'],
            stage2_producer=totals['producer2_working'],
            stage2_customer_district=totals['mapped_customer2_completed'],
            stage2_customer_building=totals['mapped_customer2_with_working_building'],
            supplied_stage2_customer_building=totals['base_improved_customer2_working'],
            stage2_chain_physical=totals['stage2_physical'],
            material_plots={kind:dict(present=len(deposits[profile,kind]),working=len(working_plots[profile,kind]))
                            for kind in ('BASE','SPEC')})

    intervals = {}
    links = defaultdict(set)
    losses = defaultdict(set)
    loss_states = {'working': defaultdict(set), 'deposit': defaultdict(set)}
    district_types = {}
    covering_districts = defaultdict(set)
    losing_quarters = {}
    harvest_turn = {}
    harvested_losses = set()
    harvest_watched = False
    poor = set()
    foundations = {}
    completions = defaultdict(list)
    clear_coast = set()
    observed_terrain = set()
    active_city_rules = {}
    founder_rules = {}
    founder_terrain = defaultdict(Counter)
    city_cue_stats = Counter()
    frontier_stats = Counter()
    floor_reviews = {}
    ambiguous_fallback = set()
    city_cue_time = Counter()
    district_profiles = defaultdict(set)
    source = load(folder/'source.json')
    seats = set(source['original_ai'])
    rhai5_width = source['map_signature'][0] if protocol.get('rhai5') else None
    rhai5_foundations = set()
    for line in (folder/'Lua.log').read_text(encoding='utf-8-sig',errors='replace').splitlines():
        if rhai5_width and 'RH_m028:' in line and 'K243 T' in line:
            match = RHAI5_FOUNDATION.search(line)
            if match:
                stamp, player, district, x, y = match.groups()
                rhai5_foundations.add((int(player), int(x) + int(y) * rhai5_width, int(stamp), district))
        elif 'CSC_FLOOR_REVIEW\t' in line:
            stamp,pid,cid,q,n,good,floor,_,_=line.split('CSC_FLOOR_REVIEW\t',1)[1].split()
            if int(stamp)>turn or int(pid) not in seats:
                continue
            key=(int(pid),int(cid),q)
            floor_reviews[key]=(int(stamp),int(n),int(good),floor=='true')
            ambiguous_fallback.discard(key)
            if protocol.get('frontier') and protocol.get('vocabulary'):
                frontier_stats['owned_reviews']+=1
                frontier_stats['owned_reviews_with_floor']+=floor=='true'
        elif 'CSC_FRONTIER_REVIEW\t' in line:
            stamp,pid,cid,q,weak,vetoes,target=line.split('CSC_FRONTIER_REVIEW\t',1)[1].split()
            if int(stamp)<=turn and int(pid) in seats:
                frontier_stats['quarter_reviews']+=1
                frontier_stats['reviews_with_weak_frontier']+=int(weak)>0
                frontier_stats['reviews_rejecting_a_terrain']+=int(vetoes)>0
                frontier_stats['reviews_selecting_a_target']+=int(target)>=0
                # Both rows come from the same city/Quarter decision. All
                # supplied sites with no frontier rival already used ordinary
                # scoring in the older policy and are excluded here.
                key=(int(pid),int(cid),q)
                reviewed,n,good,penalty=floor_reviews[key]
                if reviewed!=int(stamp):
                    raise ValueError('Frontier and floor reviews belong to different turns')
                if protocol.get('vocabulary'):
                    frontier_stats['completed_surveys_with_floor']+=penalty
                if good>0 and int(target)<0 and (n>good or int(weak)>0):
                    frontier_stats['ambiguous_supplied_reviews']+=1
                    if not penalty:
                        frontier_stats['ambiguous_reviews_using_ordinary_scores']+=1
                        ambiguous_fallback.add(key)
        elif 'CSC_LOCAL_CUE_LUA_MICROS\t' in line:
            turn_id,micros=map(int,line.split('CSC_LOCAL_CUE_LUA_MICROS\t',1)[1].split())
            if turn_id <= turn:
                city_cue_time[turn_id] += micros
        elif 'CSC_LOCAL_CUE_REVIEW\t' in line:
            stamp,_,_,evaluated,matched = line.split('CSC_LOCAL_CUE_REVIEW\t',1)[1].split()
            if int(stamp) > turn:
                continue
            city_cue_stats['city_reviews'] += 1
            city_cue_stats['legal_sites_evaluated'] += int(evaluated)
            city_cue_stats['quarter_reviews_with_signal'] += int(matched)
        elif 'CSC_LOCAL_CUE_CHANGE\t' in line:
            stamp,pid,cid,quarter,_,rule,_,_,_ = line.split('CSC_LOCAL_CUE_CHANGE\t',1)[1].split()
            if int(stamp) > turn:
                continue
            key = (int(pid),int(cid),quarter)
            if rule == '-':
                active_city_rules.pop(key,None)
                city_cue_stats['withdrawals'] += 1
            else:
                # Modifier names end in the exact terrain and integer cutoff.
                terrain,cutoff = rule.rsplit('__',1)[1].rsplit('_',1)
                active_city_rules[key] = terrain,int(cutoff)
                city_cue_stats['activations'] += 1
        elif 'CSC_MILESTONE_SERVICE_END\t' in line:
            t, count, unknown = map(int,line.split('CSC_MILESTONE_SERVICE_END\t',1)[1].split())
            if t > turn:
                continue
            if t in intervals:
                raise ValueError(f'Duplicate Service sample on turn {t}')
            intervals[t] = (count,unknown)
        elif 'CSC_MILESTONE_SERVICE_LINK\t' in line:
            t, player, quarter, stage, service, producer, customer = line.split('CSC_MILESTONE_SERVICE_LINK\t',1)[1].split()
            if int(t) <= turn:
                links[int(t)].add((int(player),quarter,stage,service,producer,customer))
        elif 'CSC_QUARTER_WATCH_' in line:
            event, _, tail = line.split('CSC_QUARTER_WATCH_',1)[1].partition('\t')
            if event == 'DISTRICT_INDEX':
                fields = dict(v.split('=',1) for v in tail.split('\t') if '=' in v)
                district_types[int(fields['index'])] = fields['districtType']
                continue
            if event == 'HARVEST_OBSERVER':
                harvest_watched = True
                continue
            if event not in ('SITE','NEIGHBOR','SUPPLIER_LOSS','HARVEST'):
                continue
            row = dict(field.split('=',1) for field in tail.split('\t') if '=' in field)
            if int(row['turn']) > turn:
                continue
            if event == 'NEIGHBOR':
                # A featureless, resourceless coast tile beside the Quarter
                # leaves a possible Harbor footprint. Ownership and a city's
                # remaining district slots still govern actual construction.
                if row['event'] == 'foundation' and 'terrain' in row and 'feature' in row:
                    site = (int(row['plot']),int(row['turn']))
                    observed_terrain.add(site)
                    if site in founder_rules:
                        founder_terrain[site][row['terrain']] += 1
                    if (row['terrain'] == 'TERRAIN_COAST' and row['resource'] == '-'
                            and row['feature'] == '-' and int(row['district']) < 0):
                        clear_coast.add(site)
                continue
            player = int(row['player'])
            if player not in seats:
                continue
            if event == 'HARVEST':
                harvest_watched = True
                harvest_turn[player,int(row['plot'])] = int(row['turn'])
            if event == 'SITE':
                if row.get('districtID') and (row['event']=='completion' or
                        row['event']=='foundation' and row.get('complete')=='true'):
                    identity = (player,row['district'],row['districtID'],row['plot'])
                    completions[identity].append(int(row['turn']))
                # Older receipts have the native district index only. Recover
                # its name from this game's censused plots; newer receipts
                # carry the type directly, even for a subsequently razed city.
                profile = profiles.get(int(row['plot']))
                if row.get('quarterType'):
                    profile = row['quarterType'].removeprefix('DISTRICT_CSC_').removesuffix('_QUARTER')
                if profile:
                    district_profiles[row['district']].add(profile)
                if row['event'] == 'foundation':
                    key = (player,int(row['plot']),int(row['turn']))
                    if key not in foundations and (player,int(row['city']),row.get('quarterType')) in ambiguous_fallback:
                        frontier_stats['foundations_after_ordinary_fallback']+=1
                        frontier_stats['supplied_foundations_after_ordinary_fallback']+=int(row['base'])>0
                    foundations[key] = row
                    rule = active_city_rules.get((player,int(row['city']),row.get('quarterType')))
                    if rule:
                        founder_rules[key[1:]] = rule
                    if int(row['base']) == 0:
                        poor.add(key)
            if event == 'SUPPLIER_LOSS':
                key = (player,int(row['quarter']),row['class'],int(row['turn']))
                losing_quarters[key] = row.get('quarterType')
                if row['lastWorking'] == 'true':
                    losses['working'].add(key)
                    loss_states['working'][key].add(supplier_tile_state(row))
                    if int(row['district']) >= 0:
                        losses['working_district_covered'].add(key)
                if row['lastDeposit'] == 'true':
                    losses['deposit'].add(key)
                    state = supplier_tile_state(row)
                    loss_states['deposit'][key].add(state)
                    if int(row['district']) >= 0:
                        covering_districts[key].add(int(row['district']))
                    # Log order excludes later actions on the same turn.
                    latest = harvest_turn.get((player,int(row['supplier'])))
                    if state == 'resource_changed_or_removed' and latest in (key[-1]-1,key[-1]):
                        harvested_losses.add(key)
    for t,(count,_) in intervals.items():
        if count != len(links[t]):
            raise ValueError(f'Active link count disagrees with receipts at turn {t}')
    # An early smoke game predated the loss watcher. Zero needs a registered
    # observer, even if no Quarter was built before that game's endpoint.
    receipt = next((folder/'pending-commands').glob('*observe-foundations.lua'),None)
    observer = receipt.read_text(encoding='utf-8-sig') if receipt else ''
    watched = 'local CSC_OBSERVE_SUPPLIER_LOSS=' in observer
    if turn==protocol['turn']:
        # A controller-verified endpoint may be stored from its autosave
        # before the last UI clock arrives. Use that arm's retained timings
        # even when another arm is cropped to this explicit endpoint.
        measured=load(folder/'measured.json')
        timing = {int(k):v for k,v in measured['clean'].items()}
        processing = measured['direct']
    else:
        # A defeated observer can end an otherwise healthy game. Use the same
        # physical census and clock window for every arm, including completed
        # games. Recalculate the publisher times inside that window too.
        from economy_guidance_timing import observed_turns
        timing,_,guidance = observed_turns(folder,turn,2)
        processing = guidance['publisher_wall']
    placement = {}
    for row in foundations.values():
        names = district_profiles[row['district']]
        profile = next(iter(names)) if len(names)==1 else 'unresolved'
        stats = placement.setdefault(profile, dict(founded=0,owned_base=0,working_base=0,
            owned_spec=0,both_materials=0,current_adjacency_3plus=0,coast_surveyed_foundations=0,clear_coast_neighbor=0,
            owned_base_and_clear_coast_neighbor=0))
        base,spec = int(row['base'])>0,int(row['spec'])>0
        stats['founded'] += 1
        stats['owned_base'] += base
        stats['working_base'] += int(row['baseWorking'])>0
        stats['owned_spec'] += spec
        stats['both_materials'] += base and spec
        site = (int(row['plot']),int(row['turn']))
        stats['coast_surveyed_foundations'] += site in observed_terrain
        coastal = site in clear_coast
        stats['clear_coast_neighbor'] += coastal
        stats['owned_base_and_clear_coast_neighbor'] += base and coastal
        if site in founder_rules:
            terrain,cutoff = founder_rules[site]
            city_cue_stats[profile+'_foundations_with_active_rule'] += 1
            if founder_terrain[site][terrain] >= cutoff:
                city_cue_stats[profile+'_foundations_on_rewarded_terrain'] += 1
                city_cue_stats[profile+'_rewarded_foundations_with_usable_base'] += base
        stats['current_adjacency_3plus'] += float(row['eligibleGold'])+float(row['eligibleProduction'])>=3
    for stats in placement.values():
        if not stats['coast_surveyed_foundations']:
            stats['clear_coast_neighbor'] = None
            stats['owned_base_and_clear_coast_neighbor'] = None
    if city_cue_time:
        city_cue_stats['lua_clock_turns'] = len(city_cue_time)
        # Stock gameplay Lua can return the same time for most reviews and a
        # whole second when a review straddles its clock tick. That would turn
        # a short pass into a misleading one-second "maximum".
        if any(value % 1000000 for value in city_cue_time.values()):
            city_cue_stats['lua_clock_resolved'] = True
            city_cue_stats['mean_lua_clock_ms'] = mean(city_cue_time.values()) / 1000
            city_cue_stats['max_lua_clock_ms'] = max(city_cue_time.values()) / 1000
        else:
            city_cue_stats['lua_clock_resolved'] = False
            city_cue_stats['whole_second_ticks'] = sum(city_cue_time.values()) // 1000000
    # The last two suppliers can disappear together. Preserve both states on
    # that single Quarter loss rather than crediting it to either tile alone.
    state_counts = {}
    for kind, events in loss_states.items():
        counts = defaultdict(int)
        for states in events.values():
            counts[' + '.join(sorted(states))] += 1
        state_counts[kind] = dict(sorted(counts.items()))
    customer_losses = None
    if watched and district_types:
        # These are the actual customer→Quarter private adjacency links in
        # this game's rules. Generic Wonder district IDs need the building
        # identity before they can be classified as a specific CSC customer.
        placements = load(folder/'stock-controls.json')['placements']
        edges = {(r[0],r[1]) for r in placements if r[1] and r[1].startswith('DISTRICT_CSC_')}
        if edges:
            customer_losses = Counter()
            for key,indices in covering_districts.items():
                district = losing_quarters.get(key)
                types = {district_types[index] for index in indices}
                if not district or 'DISTRICT_WONDER' in types:
                    customer_losses['unresolved'] += 1
                elif any((host,district) in edges for host in types):
                    customer_losses['mapped_partner_on_supplier'] += 1
                else:
                    customer_losses['other_district_on_supplier'] += 1
    report = dict(quarters=result, economy=economy(census)[0], founded=len(foundations),
        placement_by_quarter=placement,local_material_guidance=dict(city_cue_stats) if protocol.get('local_material_cues') else None,
        no_usable_owned_base_at_foundation=len(poor), endpoint_turn=turn, start_save=protocol['shared_save'],
        last_supplier_losses={k:len(losses[k]) for k in ('working','working_district_covered','deposit')} if watched else None,
        last_supplier_losses_by_material={material:{kind:sum(event[2]==material for event in losses[kind])
            for kind in ('working','working_district_covered','deposit')}
            for material in ('base','specialty')} if watched else None,
        supplier_tile_states_after_loss=state_counts if watched else None,
        district_types_covering_last_deposit=dict(Counter(
            ' + '.join(sorted(district_types[i] for i in indices)) for indices in covering_districts.values()
        )) if watched and district_types else None,
        district_cover_losses_by_relationship=dict(customer_losses) if customer_losses is not None else None,
        deposit_losses_with_matching_harvest=len(harvested_losses) if watched and harvest_watched else None,
        losses_by_quarter={k:sum(profiles.get(x[1])==k for x in losses['working']) for k in result} if watched else None,
        unresolved_service_samples=sum(unknown for _,unknown in intervals.values()),
        planner_processing={k:processing[k] for k in ('turns','average_ms','max_ms')})
    # A direct mod placement can create a district at zero production.
    # Follow the founding owner's same district and footprint. Give each
    # foundation fifty observed game turns in which a completion can occur.
    cohort = [row for row in foundations.values() if row.get('districtID') and int(row['turn'])<=turn-50]
    waits = []
    for row in cohort:
        identity = (int(row['player']),row['district'],row['districtID'],row['plot'])
        start = int(row['turn'])
        end = next((t for t in completions.get(identity,()) if t>=start),None)
        if end is not None:
            waits.append(end-start)
    report['foundation_completion'] = dict(founded_through=turn-50,identified_foundations=len(cohort),
        completed_by_endpoint=len(waits),within_10=sum(t<=10 for t in waits),
        within_25=sum(t<=25 for t in waits),within_50=sum(t<=50 for t in waits),
        median_turns_among_completions=median(waits) if waits else None)
    if rhai5_width:
        # A match identifies the direct placer. Unmatched observations also
        # include alternate RHAI callsites and versions with different logging.
        matched = [row for key, row in foundations.items()
                   if (*key, row.get('quarterType')) in rhai5_foundations]
        report['rhai5_direct_foundation_matches'] = dict(
            matched=len(matched), adjacent_owned_base=sum(int(row['base']) > 0 for row in matched))
    if protocol.get('frontier'):
        if not frontier_stats['quarter_reviews']:
            raise ValueError('No frontier review receipts in the comparison window')
        if protocol.get('vocabulary'):
            # A complete owned-site pass creates the frontier list even when
            # the list is empty. The only earlier return is an unrevealed
            # neighbor at an owned legal site. This distinguishes the old
            # fog-related floor from a real survey finding no supplied site.
            frontier_stats['incomplete_owned_surveys']=frontier_stats['owned_reviews']-frontier_stats['quarter_reviews']
            frontier_stats['incomplete_surveys_with_floor']=frontier_stats['owned_reviews_with_floor']-frontier_stats['completed_surveys_with_floor']
        report['frontier_guidance']=dict(frontier_stats)
    return report, intervals, links, timing


def service_cohorts(sample, intervals, links, *, start, split, end):
    """Split late Service output by when each physical exchange first operated."""
    # A missing early reading could make a restored exchange look new. The
    # full-game ledger starts at turn two, after the opening save is loaded.
    if any(t not in sample or intervals[t][1] for t in range(start,end+1)):
        return None
    early=set().union(*(links[t] for t in range(start,split+1)))
    late=set().union(*(links[t] for t in range(split+1,end+1)))
    def cohort(identities):
        return dict(links=len(identities),active_at_end=len(identities & links[end]),
                    late_service_turns=sum(len(identities & links[t]) for t in range(split+1,end+1)))
    return dict(first_observed_through_split=cohort(early),first_observed_after_split=cohort(late-early))


def recovery_episodes(sample, intervals, links):
    """Track a broken physical link until its return or its last continuous reading."""
    episodes, missing = [], {}
    previous, last_turn = None, None
    for turn in sorted(sample):
        if intervals[turn][1] or last_turn != turn-1:
            previous = None
            missing.clear()
        if not intervals[turn][1]:
            active = links[turn]
            if previous is not None:
                for identity in sorted(previous-active):
                    player, _, _, service, producer, customer = identity
                    row = dict(player=player, service=service, producer=producer, customer=customer,
                               first_inactive=turn, last_inactive=turn, resumed=None)
                    episodes.append(row)
                    missing[identity] = row
                for identity, row in list(missing.items()):
                    if identity in active:
                        row['resumed'] = turn
                        del missing[identity]
                    else:
                        row['last_inactive'] = turn
            previous = active
        last_turn = turn
    return episodes


def compare(folders, through=None, *, standalone_lite_reference=None):
    """Compare matched openings, optionally including standalone Lite on the same nominal seed."""
    if len({folder.name for folder in folders}) != len(folders):
        raise ValueError('Use one folder per named arm on the same seed')
    matched = [folder for folder in folders if folder != standalone_lite_reference]
    if not matched:
        raise ValueError('A matched comparison needs a control')
    opening=load(matched[0]/'source.json')
    for folder in matched[1:]:
        if opening != load(folder/'source.json'):
            raise ValueError('Opening map, roster or starting sites differ')
    if standalone_lite_reference is not None:
        # RHAI5 changes map generation. Its controls and treatments share an
        # exact turn-one save; standalone Lite supplies a player-facing target
        # on the nominal seed. All three still use the same observed turns.
        if standalone_lite_reference not in folders:
            raise ValueError('The standalone reference must be included among the measured arms')
        control = load(matched[0]/'protocol.json')
        seed = str(control['seed'])
        settings = load(matched[0].parent.parent/'study.json')['pins']['seeds'][seed]
        for folder in folders:
            protocol = load(folder/'protocol.json')
            standalone = folder==standalone_lite_reference
            same_opening = protocol['shared_save']==control['shared_save']
            right_stack = (not protocol.get('rhai5') if standalone else
                           bool(control.get('rhai5')) and protocol.get('rhai5')==control['rhai5'])
            if (str(protocol['seed'])!=seed or protocol['mode']!='native' or not right_stack
                    or not (standalone or same_opening)
                    or load(folder.parent.parent/'study.json')['pins']['seeds'][seed]!=settings):
                raise ValueError(f'Incompatible Lite benchmark settings or opening: {folder}')
    arms = {folder.name:read_arm(folder, through) for folder in folders}
    if len({arm[0]['endpoint_turn'] for arm in arms.values()}) != 1:
        raise ValueError('Endpoint turns differ')
    sample = set.intersection(*(set(intervals) for _,intervals,_,_ in arms.values()))
    if standalone_lite_reference is not None:
        # An unresolved recipient makes that turn's total a lower bound. Omit
        # the same turn everywhere when calculating the release target.
        sample = {turn for turn in sample if all(intervals[turn][1]==0 for _,intervals,_,_ in arms.values())}
    turns = set.intersection(*(set(timing) for _,_,_,timing in arms.values()))
    if not sample or not turns:
        raise ValueError('No comparable Service or timing observations')
    for folder in folders:
        report,intervals,links,timing = arms[folder.name]
        contacts = defaultdict(set)
        active = defaultdict(int)
        first_active = {}
        first_link_sample = {}
        late_active = Counter()
        endpoint = report['endpoint_turn']
        for sample_index, turn in enumerate(sorted(sample)):
            for identity in links[turn]:
                service = identity[3]
                contacts[service].add(identity)
                active[service] += 1
                first_active.setdefault(service,turn)
                first_link_sample.setdefault(identity,sample_index)
                if turn>endpoint-50:
                    late_active[service]+=1
        # Distinguish a few long-lived links from a late expansion whose
        # benefits have only just started accumulating at the common endpoint.
        at_endpoint=Counter(i[3] for i in links[endpoint]) if endpoint in sample and not intervals[endpoint][1] else None
        # A missing UI clock in one arm shortens the common Service window.
        # Report each arm's terminal state separately from that matched total.
        if endpoint in intervals and not intervals[endpoint][1]:
            actual = Counter(link[3] for link in links[endpoint])
            report['endpoint_services'] = dict(source='live',turn=endpoint,counts=dict(actual))
        elif (folder/'saved-service-endpoint.json').is_file():
            saved = load(folder/'saved-service-endpoint.json')
            receipt = (load(folder/'endpoint-autosave.json')['receipt'] if (folder/'endpoint-autosave.json').exists()
                       else load(folder/'checkpoint.json'))
            if saved['turn']==endpoint and saved['save_sha256']==receipt['sha256'] and not saved['unresolved']:
                actual = Counter(link[4] for link in saved['links'])
                report['endpoint_services'] = dict(source='reloaded save',turn=endpoint,counts=dict(actual))
        report['services'] = {s:dict(chains=len(c),active_chain_turns=active[s],first_active=first_active[s],
            last_50_chain_turns=late_active[s],active_at_endpoint=at_endpoint[s] if at_endpoint is not None else None)
            for s,c in sorted(contacts.items())}
        # Count each operating link's remaining observed turns. Comparing this
        # opportunity with its actual active turns separates late openings from
        # losses after first activation, even when some turns lack observations.
        if all(intervals[turn][1]==0 for turn in sample):
            for service, identities in contacts.items():
                available = sum(len(sample)-first_link_sample[link] for link in identities)
                report['services'][service]['observable_turns_from_activation'] = available
                report['services'][service]['inactive_turns_after_activation'] = available-active[service]
        report['active_chain_turns'] = sum(active.values())
        if endpoint==250:
            report['service_cohorts_at_turn_150']=service_cohorts(sample,intervals,links,start=2,split=150,end=250)
        # Observe loss and recovery on the same physical producer/customer
        # link. A gap in the observer or an unresolved recipient breaks the
        # sequence. Final active turns still contribute to the usual totals.
        episodes=recovery_episodes(sample,intervals,links)
        report['service_recovery_episodes']=episodes
        report['service_interruptions']=dict(Counter(row['service'] for row in episodes))
        report['service_resumptions']=dict(Counter(row['service'] for row in episodes if row['resumed'] is not None))
        peak = max(sorted(turns),key=timing.get)
        report['turn_seconds'] = dict(mean=mean(timing[t] for t in turns),maximum=timing[peak],max_turn=peak)
    return dict(common_service_samples=len(sample), common_service_turns=sorted(sample), common_popup_free_turns=len(turns),
        arms={name:data[0] for name,data in arms.items()})


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arms',type=Path,nargs='+')
    parser.add_argument('--through',type=int,help='Use the same recorded census turn in every arm')
    args=parser.parse_args()
    print(json.dumps(compare(args.arms,args.through),indent=2))
