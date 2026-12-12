"""Join signed site hints to UI previews, subsequent native contracts and Quarter foundations."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import re
from full_game_results import native_rows, quarter_rows, segments


# Both v5.32 and Workshop v5.222 emit K243 after directly founding a district.
# The city key and map coordinates identify the chosen footprint; ~1i6~
# carries the selected district's final score in this version of the log.
RHAI5_PLACEMENT = re.compile(
    r'K243 T(\d+) P(\d+) (.+?) (DISTRICT_\w+)~00c~(\d+),(\d+)~')
RHAI5_FINAL_SCORE = re.compile(r'\| ~1i6~(-?[\d.]+)')
RHAI5_HELD_SLOT = re.compile(r'into the slot kept for it since T(\d+)')
RHAI5_CAPACITY = re.compile(r'~1ig~(\d+)/(\d+)')


def opening_geography(folder):
    geography = folder.parent/'opening-map.json.gz'
    if not geography.is_file():
        return None
    with gzip.open(geography, 'rt', encoding='utf-8') as stream:
        return json.load(stream)


def opening_pair_proximity(opening, foundations):
    """Measure map opportunity separately from ownership and live placement legality."""
    if opening is None:
        return None
    plots = {plot['index']: plot for plot in opening['plots']}
    wonders = {row['type'] for row in opening['features'] if row.get('natural_wonder')}
    tags = defaultdict(set)
    for row in opening['material_tags']:
        tags[row['tag']].add(row['type'])
    results = {}
    for district in sorted({event['district'] for event in foundations}):
        prefix = district.replace('DISTRICT_CSC_', 'CLASS_CSC_').removesuffix('_QUARTER')
        base, specialty = tags[prefix+'_BASE'], tags[prefix+'_SPEC']
        if not base or not specialty:
            continue
        sites = set()
        for index, plot in plots.items():
            if plot['water'] or plot['impassable'] or plot.get('resource') or plot.get('feature') in wonders:
                continue
            ring = plot['neighbors']
            bases = {n for n in ring if plots[n].get('resource') in base}
            specs = {n for n in ring if plots[n].get('resource') in specialty}
            if bases and specs and len(bases | specs) >= 2:
                sites.add(index)
        counts = dict(opening_sites=len(sites), founded=0, exact=0, within_one=0, within_two=0)
        for event in foundations:
            if event['district'] != district:
                continue
            index = event['plot']
            one = {index, *plots[index]['neighbors']}
            two = one.union(*(plots[n]['neighbors'] for n in one))
            counts['founded'] += 1
            counts['exact'] += index in sites
            counts['within_one'] += bool(sites & one)
            counts['within_two'] += bool(sites & two)
        results[district] = counts
    return results


def customer_first_opportunities(opening,direct,seats,service,hosts,records=None):
    """Follow a Workshop customer foundation to subsequent same-owner Quarter sites."""
    if not opening or not service or not hosts:
        return None
    industry=service.removeprefix('BUILDING_CSC_').split('_')[0]
    quarter='DISTRICT_CSC_'+industry+'_QUARTER'
    base={row['type'] for row in opening['material_tags'] if row['tag']=='CLASS_CSC_'+industry+'_BASE'}
    plots={p['index']:p for p in opening['plots']}
    wonders={r['type'] for r in opening['features'] if r.get('natural_wonder')}
    # Insertion order disambiguates two decisions on the same turn. Collapse
    # repeating log records by the same native key before walking the chronology.
    history=sorted(direct,key=lambda key:key[3])
    # An opening-map site can be outside the city's working range. Look for
    # positive hints actually published by any city of this owner and count
    # a customer only once, even when several cities review it repeatedly.
    offers=defaultdict(list)
    first_use={}
    for row in records or ():
        if row['district']==quarter and row['gain']>0:
            offers[row['player'],row['plot']].append(row['turn'])
    for event in history:
        first_use.setdefault(event[2],event)
    built=defaultdict(set)
    occupied=set()
    totals=Counter()
    for i,(owner,district,plot,turn) in enumerate(history):
        occupied.add(plot)
        if district==quarter:
            built[owner].add(plot)
        if int(owner) not in seats or district not in hosts:
            continue
        totals['customer_foundations']+=1
        ring=set(plots[plot]['neighbors'])
        if built[owner] & ring:
            totals['quarter_preceded_customer']+=1
            continue
        totals['customer_first']+=1
        sites=set()
        for at in ring-occupied:
            p=plots[at]
            if p['water'] or p['impassable'] or p.get('resource') or p.get('feature') in wonders:
                continue
            if any(n not in occupied and plots[n].get('resource') in base for n in p['neighbors']):
                sites.add(at)
        if sites:
            # Opening-map geometry is an upper bound. Land may belong to a
            # different city and a Builder may already have harvested the Base.
            totals['with_opening_base_layout']+=1
            totals['later_quarter_on_layout']+=any(pid==owner and kind==quarter and at in sites
                for pid,kind,at,_ in history[i+1:])
            if records is not None:
                # Require a fresh survey after the customer and before the
                # first observed occupation. Same-turn ordering between the
                # two logs is ambiguous. A cue can expire before construction.
                targets={at for at in sites if any(
                    t>turn and (at not in first_use or t<first_use[at][3])
                    for t in offers[owner,at])}
                if targets:
                    totals['later_positive_target']+=1
                    if any(first_use.get(at,())[:2]==(owner,quarter) for at in targets):
                        totals['target_later_founded']+=1
                    elif all(at in first_use for at in targets):
                        totals['all_targets_taken_elsewhere']+=1
                    else:
                        totals['target_left_unclaimed']+=1
    return dict(totals)


def service_output_by_acquisition(site_events, service_links, resolved_turns):
    """Attribute realised link-turns to the producer's tenure under its current owner."""
    totals=defaultdict(Counter)
    founders=defaultdict(list)
    for (owner,_),events in site_events.items():
        for stamp,event,plot,quarter in events:
            if event=='foundation':
                founders[plot].append((stamp,owner,quarter))
    for seat,links in service_links.items():
        # A captured district receives a new owner-local ID. The watcher
        # reports this even when its original foundation predates observation.
        history=sorted(site_events.get(seat,()))
        origin='unobserved'
        i=0
        for turn,kind,_ in sorted(links):
            if turn not in resolved_turns:
                continue
            while i<len(history) and history[i][0]<=turn:
                stamp=history[i][0]
                events=set()
                while i<len(history) and history[i][0]==stamp:
                    _,event,plot,quarter=history[i]
                    if event=='ownership-change':
                        # Recapture can create a new district ID for the
                        # leader who originally chose this same footprint.
                        prior=[f for f in founders[plot] if f[0]<stamp]
                        if prior:
                            latest=max(f[0] for f in prior)
                            owners={f[1:] for f in prior if f[0]==latest}
                            if len(owners)==1:
                                founder,kind_at_foundation=owners.pop()
                                if kind_at_foundation==quarter:
                                    event='returned_to_founder' if founder==seat[0] else 'other_founder'
                    events.add(event)
                    i+=1
                origin=next(iter(events)) if len(events)==1 else 'unobserved'
            totals[origin][kind]+=1
    return {origin:dict(counts) for origin,counts in totals.items()}


def foundation_supply(opening, foundations, neighbors):
    """Split the no-owned-Base metric by the actual surrounding land at foundation."""
    if opening is None:
        return None
    tags = defaultdict(set)
    for row in opening['material_tags']:
        tags[row['tag']].add(row['type'])
    rings = {p['index']:set(p['neighbors']) for p in opening['plots']}
    groups = {}
    for f in foundations:
        if f['base']:
            group = 'owned_base'
        else:
            tag = f['district'].replace('DISTRICT_CSC_', 'CLASS_CSC_').removesuffix('_QUARTER')+'_BASE'
            ring = neighbors.get((f['turn'],f['plot']),{})
            # Use the opening only for hex topology and the installed material
            # catalogue. Ownership, resources and district cover can all change.
            if tag not in tags or ring.keys()!=rings.get(f['plot']):
                group = 'unobserved_ring'
            else:
                deposits = [row for row in ring.values() if row['resource'] in tags[tag]]
                if any(row['owner']=='-1' and row['district']=='-1' for row in deposits):
                    group = 'unowned_base_on_open_plot'
                elif deposits:
                    group = 'other_mapped_base'
                else:
                    group = 'no_mapped_base'
        counts = groups.setdefault(group,dict(founded=0,produced_service=0,observed_service_link_turns=0))
        counts['founded'] += 1
        turns = f['recorded_service_link_turns']
        if turns:
            counts['produced_service'] += 1
            counts['observed_service_link_turns'] += turns
    return groups


def city_center_starts(foundations,neighbors,center_index):
    """Count the opening geometry before later settlement or conquest."""
    counts=defaultdict(Counter)
    for event in foundations:
        row=counts[event['district']]
        row['founded']+=1
        ring=neighbors.get((event['turn'],event['plot']),{})
        # An incomplete observation can confirm a neighbor, but cannot
        # disprove one. Keep incomplete rings out of both numerator and base.
        if center_index is None or len(ring)!=6:
            continue
        row['observed']+=1
        beside=any(p.get('district')==center_index and p.get('owner')==event['player']
                   for p in ring.values())
        row['beside_center']+=int(beside)
        row['beside_center_with_owned_base']+=int(beside and event['base']>0)
    return dict(counts)


def service_by_starting_host(foundations, neighbors, indices, links, turns, service, hosts):
    """Compare operating links by whether an owned buyer footprint existed at foundation."""
    host_ids={indices[name] for name in hosts}
    seen=set()
    result=defaultdict(Counter)
    for event in foundations:
        district=event['district'].removeprefix('DISTRICT_CSC_').removesuffix('_QUARTER')
        if not service.startswith(f'BUILDING_CSC_{district}_'):
            continue
        owner,producer,start=event['player'],event['district_id'],event['turn']
        if producer is None or (owner,producer) in seen:
            continue
        seen.add((owner,producer))
        ring=neighbors.get((start,event['plot']),{})
        present=any(n['owner']==owner and n['district'] in host_ids for n in ring.values())
        group='host_present' if present else 'host_absent' if len(ring)==6 else 'ring_incomplete'
        duration=sum(start<=t and t in turns and kind==service for t,kind,_ in links.get((owner,producer),()))
        counts=result[group]
        counts.update(founded=1,with_base=event['base']>0,ever_operated=duration>0,service_turns=duration)
    return dict(result)


def supplied_customer_followthrough(censuses, foundations, events, links, resolved, direct, service, hosts,
                                    reviews=None, neighbors=None):
    """Follow an original owner's supplied Quarter through its first ordinary Service customer.

    The first qualifying census must be by T175 to allow time for another
    district slot. The census gives physical readiness every 25 turns. Daily
    Service links can capture exchanges that opened and closed between visits.
    Stop at a transfer even if the original player later recaptures the site.
    """
    industry, stage = re.fullmatch(r'BUILDING_CSC_(\w+)_STAGE_([23])_SERVICE', service).groups()
    district = f'DISTRICT_CSC_{industry}_QUARTER'
    by_plot = defaultdict(set)
    for (owner, seller), changes in events.items():
        for turn, event, plot, _ in changes:
            by_plot[plot].add((turn, owner, seller, event))
    orders = defaultdict(list)
    ordinary = defaultdict(list)
    empire_first_host = {}
    for (owner, kind, _, turn), choice in direct.items():
        if kind in hosts:
            orders[owner, choice['city_name']].append(turn)
            empire_first_host[owner] = min(turn,empire_first_host.get(owner,turn))
        if choice.get('ordinary'):
            ordinary[owner,choice['city_name']].append(choice)
    history = defaultdict(list)
    for turn, rows in censuses:
        for q in rows:
            if q['profile'] != industry:
                continue
            supplied = q['ready'] and any(c=='BASE' and w=='true' for _,c,_,w in q['materials'])
            paired = any(st==stage and h in hosts and ready=='true' for _,st,h,ready,_ in q['customers'])
            history[str(q['player']), q['plot']].append((turn, supplied, paired))
    counts = defaultdict(Counter)
    seen = set()
    for f in sorted(foundations, key=lambda row: row['turn']):
        owner, plot, seller, start = f['player'], f['plot'], f['district_id'], f['turn']
        if f['district'] != district or not seller or plot in seen:
            continue
        seen.add(plot)
        end = min((t-1 for t,p,id_,event in by_plot[plot] if t>=start and (p,id_)!=(owner,seller)),
                  default=250)
        observations = [row for row in history[owner,plot] if start<=row[0]<=end]
        first = next((row for row in observations if row[0]<=175 and row[1]), None)
        if first is None:
            continue
        turn, _, paired = first
        counts_for_site = counts['with_customer' if paired else 'without_customer']
        counts_for_site['sites'] += 1
        later = [row for row in observations if row[0]>=turn]
        counts_for_site['ever_customer'] += any(c for _,_,c in later)
        counts_for_site['ever_supplied_customer'] += any(s and c for _,s,c in later)
        active = {t for t,kind,_ in links.get((owner,seller),()) if turn<=t<=end and t in resolved and kind==service}
        counts_for_site['ever_service'] += bool(active)
        counts_for_site['active_producer_turns'] += len(active)
        # RHAI5's direct orders allow a further split between a district
        # chosen elsewhere and a city that never ordered this customer type.
        winner = f.get('rhai5_winner')
        if winner:
            host_orders = [t for t in orders[owner,winner['city_name']] if t<=end]
            when = ('before_quarter' if host_orders and min(host_orders)<winner['turn']
                    else 'at_or_after_quarter' if host_orders else 'no_order')
            counts_for_site['rhai5_'+when] += 1
            if not paired and not any(t<turn for t in host_orders):
                # The Workshop can spend its next slot before the stock
                # production queue admits a district. Follow the first
                # ordinary choice from the supplied census. A city with
                # two supplied industries can contribute one case to each.
                other = [c for c in ordinary[owner,winner['city_name']]
                         if winner['turn']<c['turn']<=end]
                if not host_orders:
                    counts_for_site['later_slot_after_foundation'] += bool(other)
                after = [c for c in other if turn<=c['turn']]
                if after:
                    # Preserve planner log order on a same-turn tie.
                    choice = min(after,key=lambda c:c['turn'])
                    chose_host = choice['district'] in hosts
                    counts_for_site['open_choice_observed'] += 1
                    counts_for_site['open_choice_selected_host'] += chose_host
                    if chose_host and neighbors is not None:
                        ring=neighbors.get((start,plot),{})
                        landing=choice.get('plot') in ring
                        counts_for_site['open_choice_host_on_verified_neighbor'] += landing
                        if landing:
                            counts_for_site['open_choice_linked_producer_later_operating'] += any(
                                t>=choice['turn'] for t in active)
                    if not host_orders:
                        counts_for_site['next_slot_'+choice['district']] += 1
                        counts_for_site['next_slot_explicitly_held'] += 'slot_held_since' in choice
                        counts_for_site['next_slot_empire_previously_founded_host'] += (
                            owner in empire_first_host and empire_first_host[owner]<choice['turn'])
                    if reviews is not None:
                        choices = reviews.get((owner,f['city']),{})
                        stamp = max((t for t,row in choices.items() if row.get('surveyed') and t<choice['turn']),
                                    default=None)
                        if stamp is not None:
                            prev = choices[stamp]
                            cue = bool(hosts.intersection(prev.get('published',())))
                            counts_for_site['open_choice_preceding_survey'] += 1
                            counts_for_site['open_choice_preceding_host_cue'] += cue
                            counts_for_site['open_choice_host_selected_after_cue'] += cue and chose_host
                            if not host_orders:
                                counts_for_site['next_slot_preceding_survey'] += 1
                                if 'admitted' in prev:
                                    counts_for_site['next_slot_survey_reported_admission'] += 1
                                    counts_for_site['next_slot_survey_zero_admitted'] += prev['admitted']==0
                                counts_for_site['next_slot_survey_published_host_cue'] += cue
    return dict(counts)


def workshop_customer_choices(events, city_names, foundations, direct=None):
    """Follow each city's first prepared customer type to its next ordinary order.

    Both systems write the same Lua log. Process in receipt order so a review
    after foundation on the same turn can never explain that decision. Several
    types can wait for one slot, so keep the distinct order count too.
    """
    names = {key:set(value) for key,value in city_names.items()}
    for event in foundations:
        winner = event.get('rhai5_winner')
        if winner:
            names.setdefault((event['player'],event['city']),set()).add(winner['city_name'])
    cities=defaultdict(set)
    for (pid,cid),labels in names.items():
        for label in labels:
            cities[pid,label].add(cid)
    latest, pending, seen, orders = {}, {}, set(), set()
    counts=defaultdict(Counter)
    comparisons=[]
    for kind,pid,cid,turn,host,plot in events:
        if kind!='order':
            latest[pid,cid]=(kind,host,plot,turn)
            if kind=='prepared' and (pid,cid,host) not in seen:
                pending[pid,cid,host]=turn
                seen.add((pid,cid,host))
            continue
        # K243 identifies a city by name. Decline ambiguous ID/name joins.
        ids=cities.get((pid,cid),())
        if len(ids)!=1:
            continue
        city=next(iter(ids))
        if len(names[pid,city])!=1:
            continue
        state,offered,target,review=latest.get((pid,city),('none',None,None,None))
        for key in list(pending):
            if key[:2]!=(pid,city):
                continue
            prepared=pending.pop(key)
            orders.add((pid,city,turn,host,plot))
            wanted=key[2]
            category=('signed' if state in ('prepared','available') else state) if offered==wanted else (
                'different_host' if offered and state!='miss' else 'no_cue')
            bucket=counts[category]
            bucket['cases']+=1
            bucket['chose_type']+=int(host==wanted)
            bucket['chose_target']+=int(host==wanted==offered and target==plot and state!='miss')
            # K243 gives the winner's type weight and final score. It does
            # not print rejected sites. Keep reservations separate since
            # even a better ordinary score cannot override a kept choice.
            receipt=(direct or {}).get((pid,host,plot,turn),{})
            comparisons.append(dict(player=pid,city=cid,wanted=wanted,prepared=prepared,
                                    last_review=review,state=category,target=target if offered==wanted else None,
                                    turn=turn,winner=host,plot=plot,score=receipt.get('score'),
                                    type_weight=receipt.get('type_weight'),
                                    priority=receipt.get('priority')))
    return dict(prepared_city_types=len(seen),distinct_orders=len(orders),by_last_review=dict(counts),
                no_matched_order=len(pending),comparisons=comparisons)


def prepared_customer_choices(preparations, city_names, queries, selections):
    """Compare stock type choices during a prepared working site's interest window.

    The strategy belongs to the player. A production selection can match
    several overlapping city reviews. Count each recorded selection once,
    giving the requesting city precedence. Start on the following turn:
    the archive does not order same-turn Lua and native production records.
    """
    local, other, unknown = set(), set(), set()
    reads = set()
    for turn, pid, cid, host in preparations:
        names = city_names.get((pid,cid), set())
        for day in range(turn+1, turn+12):
            if (day,pid,host) in queries:
                reads.add((pid,cid,host))
            for name in selections.get((day,pid,host), ()):
                event = (day,pid,name,host)
                if len(names)!=1:
                    unknown.add(event)
                elif name in names:
                    local.add(event)
                else:
                    other.add(event)
    return dict(prepared_city_types=len({(p,c,h) for _,p,c,h in preparations}),
                with_native_strategy_query=len(reads), local_selections=len(local),
                other_city_selections=len(other-local-unknown), unresolved_city_selections=len(unknown-local))


def next_slot_choices(direct,foundations,neighbors,indices,records,seats):
    """Follow a Quarter to the city's next ordinary Workshop foundation."""
    events=defaultdict(list)
    for (pid,_,_,_),choice in direct.items():
        if int(pid) in seats:
            events[pid,choice['city_name']].append(choice)
    districts={index:name for name,index in indices.items()}
    physical={(f['player'],f['plot'],f['district'],f['rhai5_winner']['turn']):f
              for f in foundations if 'rhai5_winner' in f}
    positive={(r['player'],c['turn'],c['district'],c['plot'])
              for r in records if r['gain']>0 for c in r.get('rhai5_choices',())
              if c['outcome']=='quarter_on_target'}
    rows=[]
    for (pid,city),choices in events.items():
        prior=set()
        for i,first in enumerate(choices):
            district=first['district']
            if district.startswith('DISTRICT_CSC_') and district.endswith('_QUARTER'):
                other=next((c for c in choices[i+1:] if c['ordinary'] and c['turn']>first['turn']),None)
                if other:
                    row=dict(player=pid,city=city,first=district,first_turn=first['turn'],
                             prior_types=sorted(prior),next=other['district'],turn=other['turn'],plot=other['plot'])
                    if 'slots_after' in other:
                        row['slots_after'],row['capacity']=other['slots_after'],other['capacity']
                    second=physical.get((pid,other['plot'],other['district'],other['turn']))
                    if second:
                        ring=neighbors.get((second['turn'],second['plot']),{})
                        row.update(base=second['base'],specialty=second['spec'],complete_ring=len(ring)==6,
                            adjacent_districts=sorted({districts[p['district']] for p in ring.values()
                                if p['owner']==pid and p['district'] in districts}),
                            positive_offer=(pid,other['turn'],other['district'],other['plot']) in positive,
                            service_turns=second['recorded_service_link_turns'])
                    rows.append(row)
            prior.add(district)
    return rows


def read(folder, *, service=None, hosts=()):
    source=json.loads((folder/'source.json').read_text())
    seats=set(source['original_ai'])
    width=source['map_signature'][0] if source.get('map_signature') else None
    active={}
    reviewed=set()
    latest_supply={}
    by_review={}
    records=[]
    foundations=[]
    neighbors=defaultdict(dict)
    district_indices={}
    qualified_reviews=[]
    # A review may see several targets and may recur after a load. Use one
    # original AI city/turn per gate. Signed preparation can precede ordinary
    # queue admission, so it has its own counter in both benchmark profiles.
    customer_reviews=defaultdict(set)
    workshop_events=[]
    # Each review ends with CSC_LOCAL_CUE_REVIEW. Signed patterns supersede
    # earlier single clues in the same pass. A failed search leaves the
    # single clue in place when there was one.
    review_signal={}
    prepared_working=set()
    type_queries=set()
    type_selections=defaultdict(set)
    city_names=defaultdict(set)
    # Optional historical comparison, compiled from existing receipts.
    # An absent admission line is unknown. A named cue is evidence of a
    # publication on that review, independent of which district was chosen.
    slot_reviews=defaultdict(lambda:defaultdict(dict))
    host_only_offers=set()
    placement_choices=Counter()
    rival_districts=Counter()
    direct={}
    service_links=defaultdict(set)
    site_events=defaultdict(set)
    resolved_turns=set()
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_LOCAL_CUE_REVIEW\t' in line:
                turn,pid,cid,*_=line.split('CSC_LOCAL_CUE_REVIEW\t',1)[1].split()
                if service: slot_reviews[pid,cid][int(turn)]['surveyed']=True
                signal=review_signal.pop((pid,cid),('none',None,None))
                workshop_events.append((signal[0],pid,cid,int(turn),*signal[1:]))
            elif 'CSC_LITE_CUSTOMER_SEARCH_MISS\t' in line:
                turn,pid,cid,host,*_=line.split('CSC_LITE_CUSTOMER_SEARCH_MISS\t',1)[1].split()
                review_signal.setdefault((pid,cid),('miss',host,None))
            elif service and 'CSC_LITE_SERVICE_SITE_PATTERN\t' in line:
                turn,pid,cid,host,*_=line.split('CSC_LITE_SERVICE_SITE_PATTERN\t',1)[1].split()
                slot_reviews[pid,cid][int(turn)].setdefault('published',set()).add(host)
            elif 'CSC_LIGHT_CUSTOMER_REVIEW\t' in line:
                turn,pid,cid,mapped,admitted,_=line.split('CSC_LIGHT_CUSTOMER_REVIEW\t',1)[1].split()
                if int(pid) in seats and int(mapped)>0:
                    if service: slot_reviews[pid,cid][int(turn)]['admitted']=int(admitted)
                    key=turn,pid,cid
                    customer_reviews['mapped'].add(key)
                    if int(admitted)>0:
                        customer_reviews['admitted'].add(key)
            elif 'CSC_LIGHT_CUSTOMER\t' in line:
                turn,pid,cid,host,plot,_,rank=line.split('CSC_LIGHT_CUSTOMER\t',1)[1].split()
                if int(pid) in seats:
                    review_signal[pid,cid]=('single',host,int(plot))
                    if service: slot_reviews[pid,cid][int(turn)].setdefault('published',set()).add(host)
                    customer_reviews['single_cue'].add((turn,pid,cid))
                    if int(rank)>=5:
                        customer_reviews['single_cue_for_founded'].add((turn,pid,cid))
                        customer_reviews['founded_customer_sites'].add((pid,cid,host,plot))
            elif 'CSC_LIGHT_STRATEGY_QUERY\t' in line:
                turn,pid,item=line.split('CSC_LIGHT_STRATEGY_QUERY\t',1)[1].split()
                if item.startswith('DISTRICT_') and int(pid) in seats:
                    type_queries.add((int(turn),pid,item))
            elif 'CSC_LITE_CUSTOMER_INVESTMENT\t' in line:
                turn,pid,cid,host,plot,timing,supply=line.split('CSC_LITE_CUSTOMER_INVESTMENT\t',1)[1].split()
                if int(pid) in seats:
                    review_signal[pid,cid]=(timing,host,int(plot))
                    if service: slot_reviews[pid,cid][int(turn)].setdefault('published',set()).add(host)
                    customer_reviews['signed_'+timing].add((turn,pid,cid))
                    if timing=='prepared' and supply=='working_supply':
                        prepared_working.add((int(turn),pid,cid,host))
            elif 'CSC_RHAI5_LAYOUT_REVIEW\t' in line:
                t,p,c,d,count,first,target,gain=line.split('CSC_RHAI5_LAYOUT_REVIEW\t',1)[1].split()
                if int(p) in seats:
                    qualified_reviews.append(dict(turn=int(t),player=p,city=c,district=d,count=int(count),
                                                  example=int(first),target=int(target),gain=int(gain)))
            elif 'CSC_RHAI5_HOST_LAYOUT\t' in line:
                turn,player,city,district,plot=line.split('CSC_RHAI5_HOST_LAYOUT\t',1)[1].split()
                host_only_offers.add((int(turn),player,city,district,int(plot)))
            elif 'CSC_FLOOR_REVIEW\t' in line:
                t,p,c,d,_,good,_,target,_=line.split('CSC_FLOOR_REVIEW\t',1)[1].split()
                reviewed.add((p,c,d))
                latest_supply[p,c,d]=(t,target,int(good))
                old=active.pop((p,c,d),None)
                if old is not None:
                    old['until']=int(t)
            elif 'CSC_VOCAB_SITE\t' in line:
                t,p,c,name,d,plot,gain,margin,floor,rules,*rival=line.split('CSC_VOCAB_SITE\t',1)[1].split()
                if int(p) not in seats:
                    continue
                city_names[p,c].add(name)
                row=dict(turn=int(t),player=p,city=c,name=name,district=d,plot=int(plot),gain=int(gain),
                         margin=int(margin),rules=rules.split(','),until=None,bids=[])
                survey=latest_supply.get((p,c,d))
                if survey and survey[:2]==(t,plot):
                    row['supplied_sites']=survey[2]
                active[p,c,d]=row
                by_review[t,p,c,d]=row
                records.append(row)
            elif 'CSC_LITE_SLOT_DEFERRED\t' in line or 'CSC_LITE_EXCHANGE_WITHHELD\t' in line:
                # Both experiments log the candidate before arbitration.
                # Exchange plans can protect either end of a pair, so only
                # the older slot experiment identifies a customer here.
                slot='CSC_LITE_SLOT_DEFERRED\t' in line
                tag='CSC_LITE_SLOT_DEFERRED\t' if slot else 'CSC_LITE_EXCHANGE_WITHHELD\t'
                t,p,c,d,plot,*partner=line.split(tag,1)[1].split()
                row=active.get((p,c,d))
                if row and row['turn']==int(t) and row['plot']==int(plot):
                    if slot:
                        row['deferred_for_customer']=(partner[0],int(partner[1]))
                    else:
                        row['withheld_for_exchange']=True
                    row['until']=int(t)
                    del active[p,c,d]
            elif 'CSC_LIGHT_PLAN_SUPPLY\t' in line:
                t,p,c,d,plot,base,spec = line.split('CSC_LIGHT_PLAN_SUPPLY\t',1)[1].split()
                row = by_review.get((t,p,c,d))
                if row and row['plot'] == int(plot):
                    # The policy prints a plot only when exactly one copy
                    # supplies this class. -1 can mean zero OR multiple.
                    row['single_deposits'] = {kind:int(index) for kind,index in
                                              [('base',base),('spec',spec)] if int(index)>=0}
            elif width and 'RH_m028:' in line and 'K243 T' in line:
                match=RHAI5_PLACEMENT.search(line)
                if match:
                    turn,p,name,d,x,y=match.groups()
                    plot=int(x)+width*int(y)
                    score=RHAI5_FINAL_SCORE.search(line)
                    # Aqueducts and several reserved projects use another
                    # log format. They can still consume an offered tile.
                    choice=dict(turn=int(turn),district=d,plot=plot,city_name=name,ordinary='~1ig~' in line,
                                score=float(score[1]) if score else None)
                    capacity=RHAI5_CAPACITY.search(line)
                    if capacity:
                        choice['slots_after'],choice['capacity']=map(int,capacity.groups())
                    held = RHAI5_HELD_SLOT.search(line)
                    if held:
                        # RH_DPL's ordinary district loop compares a qualifying
                        # kept candidate before an unkept one, then their scores
                        # within the same class. Only label explicit receipts.
                        choice['slot_held_since'] = int(held[1])
                        choice['priority']='kept'
                    elif 'first: the inland Harbor' in line:
                        choice['priority']='inland_harbor'
                    elif 'the Government Plaza city, its next slot' in line:
                        choice['priority']='plaza_city'
                    type_weight=re.search(r'~1i7~(-?[\d.]+)~',line)
                    if type_weight:
                        choice['type_weight']=float(type_weight[1])
                    direct[p,d,plot,int(turn)]=choice
                    if choice['ordinary'] and int(p) in seats:
                        workshop_events.append(('order',p,name,int(turn),d,plot))
                    for row in active.values():
                        if row['gain']<=0 or 'rhai5_resolved' in row or (row['player'],row['name'])!=(p,name):
                            continue
                        # Count each active positive offer separately. The
                        # other Quarter in a city can have its own offer.
                        on_target=plot==row['plot']
                        if row['district']==d:
                            outcome='quarter_on_target' if on_target else 'quarter_elsewhere'
                        else:
                            outcome='other_district_on_target' if on_target else 'other_district_elsewhere'
                            row.setdefault('other_rhai5_placements',[]).append(dict(choice,on_target=on_target))
                            if on_target:
                                rival_districts[d]+=1
                        placement_choices[outcome]+=1
                        row.setdefault('rhai5_choices',[]).append(dict(choice,outcome=outcome))
                        if on_target or row['district']==d:
                            # Leave the record for the delayed foundation
                            # observer, but the original choice has closed.
                            row['rhai5_resolved']=outcome
            elif 'CSC_VOCAB_NATIVE\t' in line:
                ui,t,p,c,name,d,plot,preview,rival,other,can,used,allowed=line.split('CSC_VOCAB_NATIVE\t',1)[1].split()
                row=by_review.get((t,p,c,d))
                if row and row['plot']==int(plot):
                    row['ui']=dict(turn=int(ui),preview=int(preview),rival=int(rival),
                                   other=int(other) if other!='-' else None,can=can=='true',
                                   used=int(used),allowed=int(allowed))
            elif 'CSC_MILESTONE_SERVICE_LINK\t' in line:
                turn,p,_,_,kind,producer,customer=line.split('CSC_MILESTONE_SERVICE_LINK\t',1)[1].split()
                if int(p) in seats:
                    service_links[p,producer].add((int(turn),kind,customer))
            elif 'CSC_MILESTONE_SERVICE_END\t' in line:
                turn,_,unreadable=line.split('CSC_MILESTONE_SERVICE_END\t',1)[1].split()
                if int(unreadable)==0:
                    resolved_turns.add(int(turn))
            elif 'CSC_QUARTER_WATCH_DISTRICT_INDEX\t' in line:
                fields=dict(item.split('=',1) for item in line.split('CSC_QUARTER_WATCH_DISTRICT_INDEX\t',1)[1].split())
                district_indices[fields['districtType']]=fields['index']
            elif 'CSC_QUARTER_WATCH_NEIGHBOR\t' in line and 'event=foundation' in line:
                fields=dict(item.split('=',1) for item in line.split('CSC_QUARTER_WATCH_NEIGHBOR\t',1)[1].split())
                neighbors[int(fields['turn']),int(fields['plot'])][int(fields['neighbor'])]=fields
            elif 'CSC_QUARTER_WATCH_SITE\t' in line:
                fields=dict(item.split('=',1) for item in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split() if '=' in item)
                if fields['event'] in ('foundation','ownership-change') and fields.get('districtID'):
                    site_events[fields['player'],fields['districtID']].add(
                        (int(fields['turn']),fields['event'],int(fields['plot']),fields['quarterType']))
                if fields['event']!='foundation' or int(fields['player']) not in seats:
                    continue
                row=active.pop((fields['player'],fields['city'],fields['quarterType']),None)
                event=dict(turn=int(fields['turn']),plot=int(fields['plot']),base=int(fields['base']),
                           spec=int(fields['spec']) if 'spec' in fields else None,
                           district=fields['quarterType'],player=fields['player'],city=fields['city'],
                           district_id=fields.get('districtID'))
                event['previously_reviewed']=(event['player'],event['city'],event['district']) in reviewed
                if row:
                    row['foundation']=event['plot']
                    row['until']=event['turn']+1
                    event.update(target=row['plot'],name=row['name'])
                    event['supplied_sites']=row.get('supplied_sites')
                    if row['plot']==event['plot'] and 'single_deposits' in row:
                        event['single_deposits']=row['single_deposits']
                        event['site_review_turn']=row['turn']
                foundations.append(event)
    # Lua offers survive in the merged log. Use the matching active native
    # session for each turn, including production bids made before recovery.
    deferred=[]
    published=[]
    for row in records:
        if 'deferred_for_customer' in row or 'withheld_for_exchange' in row:
            deferred.append(row)
        else:
            published.append(row)
    records=published
    for fields in native_rows(segments(folder),'AI_CityBuild.csv'):
        if prepared_working and len(fields)>6 and fields[5].startswith('DISTRICT_') and fields[1].isdigit():
            type_selections[int(fields[0]),fields[1],fields[5]].add(fields[2])
        if len(fields)<10 or fields[5]!='SUBMITTED' or 'DISTRICT_CSC_' not in fields[8]:
            continue
        t=int(fields[0])
        for row in records:
            if (row['player'],row['name'],row['district'])==(fields[1],fields[2],fields[8]) and (
                    row['turn']<=t and (row['until'] is None or t<row['until'])):
                row['bids'].append((t,fields[9]))
    # The observer can report a new foundation one turn after the direct
    # planner. Joining by physical plot as well as district and owner also
    # works when the city had no active cue or its callbacks arrived first.
    for event in foundations:
        event['recorded_service_link_turns']=None
        if resolved_turns and event['district_id']:
            links=service_links[event['player'],event['district_id']]
            event['recorded_service_link_turns']=sum(turn in resolved_turns for turn,_,_ in links)
        for stamp in (event['turn'],event['turn']-1):
            winner=direct.get((event['player'],event['district'],event['plot'],stamp))
            if winner:
                event['rhai5_winner']=winner
                break
    shared_targets=[]
    by_placement={(e['player'],e['city'],e['plot'],e['district'],e['rhai5_winner']['turn']):e
                  for e in foundations if 'rhai5_winner' in e}
    for row in records:
        if row.get('rhai5_resolved')!='other_district_on_target':
            continue
        winner=row['rhai5_choices'][-1]
        built=by_placement.get((row['player'],row['city'],row['plot'],winner['district'],winner['turn']))
        if built is None or built.get('target')!=row['plot']:
            continue
        # Both plans named this plot. Follow the winning producer by
        # district ID; a city's other Quarter may host a different Service.
        later=next((e for e in foundations if e['player']==row['player'] and e['city']==row['city']
                    and e['district']==row['district'] and e['turn']>=winner['turn']),None)
        shared_targets.append(dict(city=row['name'],turn=winner['turn'],plot=row['plot'],
                                   displaced=row['district'],built=built['district'],base=built['base'],
                                   winner_supplied_sites=built.get('supplied_sites'),
                                   displaced_supplied_sites=row.get('supplied_sites'),
                                   winner_service_link_turns=built['recorded_service_link_turns'],
                                   displaced_foundation_turn=later['turn'] if later else None))
    families=Counter()
    clue_counts=Counter()
    head_to_head=Counter()
    for row in records:
        families.update({rule.split('_')[1] for rule in row['rules']})
        clue_counts[len(row['rules'])]+=1
        ui=row.get('ui')
        if ui and ui['other'] is not None:
            # The rival was selected on the modeled *change*. This compares
            # both plots' complete private previews, including ordinary rules.
            difference=ui['preview']-ui['other']
            result='ahead' if difference>0 else 'behind' if difference<0 else 'tied'
            head_to_head[result]+=1
    script=folder/'local-gameplay.lua'
    observed_layouts=bool(qualified_reviews) or (script.is_file() and b'CSC_RHAI5_LAYOUT_REVIEW' in script.read_bytes())
    signed_timing=bool(customer_reviews['signed_prepared'] or customer_reviews['signed_available']) or any(
        p.is_file() and b'CSC_LITE_CUSTOMER_INVESTMENT' in p.read_bytes()
        for p in (folder/'lite-release/Lua_UI/AI/CSC_AI_Lite.lua',script))
    # A two-material site can earn +6 in both arms. Limit this count to the
    # extension's own footprints and match the native read to the same review.
    host_reads=[r for r in records if r['gain']==6 and r.get('ui',{}).get('preview',0)>0 and
                (r['turn'],r['player'],r['city'],r['district'],r['plot']) in host_only_offers]
    opening = opening_geography(folder)
    followthrough = None
    if (service and hosts and re.fullmatch(r'BUILDING_CSC_\w+_STAGE_[23]_SERVICE', service)
            and (folder/'full-census-250.json').is_file()):
        snapshots = ((t,quarter_rows(folder/f'full-census-{t}.json')) for t in range(25,251,25)
                     if (folder/f'full-census-{t}.json').is_file())
        followthrough = supplied_customer_followthrough(snapshots,foundations,site_events,service_links,
                                                       resolved_turns,direct,service,set(hosts),slot_reviews,neighbors)
    return dict(reviews=len(records),site_count=len({(r['district'],r['plot']) for r in records}),
                established_customer_only_offers=len(host_only_offers),
                established_customer_only_positive_reads=len(host_reads),
                foundation_supply=foundation_supply(opening,foundations,neighbors),
                service_output_by_acquisition=service_output_by_acquisition(site_events,service_links,resolved_turns),
                opening_pair_proximity=opening_pair_proximity(opening,foundations),
                customer_first_opportunities=customer_first_opportunities(opening,direct,seats,service,hosts,records),
                center_at_foundation=city_center_starts(foundations,neighbors,district_indices.get('DISTRICT_CITY_CENTER')),
                supplied_customer_followthrough=followthrough,
                service_by_starting_host=service_by_starting_host(foundations,neighbors,district_indices,
                    service_links,resolved_turns,service,hosts) if service else None,
                qualified_layout_reviews=len(qualified_reviews) if observed_layouts else None,
                qualified_reviews_with_positive_cue=sum(r['gain']>0 for r in qualified_reviews) if observed_layouts else None,
                qualified_layouts=qualified_reviews,
                families=dict(families),clues_per_review=dict(sorted(clue_counts.items())),
                target_vs_modeled_rival=dict(head_to_head),native_previews=sum('ui' in r for r in records),
                eligible=sum(r.get('ui',{}).get('can',False) for r in records),
                reviews_with_submissions=sum(bool(r['bids']) for r in records),
                exact_foundations=sum(e.get('target')==e['plot'] for e in foundations),
                positive_offer_placement_choices=dict(placement_choices),
                districts_consuming_positive_targets=dict(rival_districts),
                before_first_review=dict(Counter('with_base' if e['base'] else 'without_base'
                                                 for e in foundations if not e['previously_reviewed'])),
                shared_quarter_targets=shared_targets,
                next_slot_choices=next_slot_choices(direct,foundations,neighbors,district_indices,records,seats),
                workshop_customer_choices=workshop_customer_choices(workshop_events,city_names,foundations,direct)
                    if direct and signed_timing else None,
                prepared_customer_choices=prepared_customer_choices(prepared_working,city_names,type_queries,type_selections)
                    if signed_timing else None,
                customer_placement={key:len(customer_reviews[key]) if not key.startswith('signed_') or signed_timing else None for key in
                    ('mapped','admitted','single_cue','single_cue_for_founded','founded_customer_sites',
                     'signed_prepared','signed_available')},
                foundations=foundations,records=records,deferred_quarter_proposals=deferred)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--details',action='store_true')
    parser.add_argument('--service',help='Service building type to follow from Quarter foundation')
    parser.add_argument('--host',action='append',help='Customer district type; repeat for its replacements')
    args=parser.parse_args()
    if bool(args.host)!=bool(args.service):
        parser.error('Supply both the Service and its customer district family')
    report=read(args.folder,service=args.service,hosts=args.host)
    if not args.details:
        report.pop('records')
        report.pop('qualified_layouts')
    print(json.dumps(report,indent=2))
