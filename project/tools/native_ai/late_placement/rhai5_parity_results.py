"""Compare matched RHAI5 controls and treatments to standalone Lite across nominal seeds."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from driver import load, require, write_json
from full_game_results import census, customer_coverage, economy, quarter_rows
from large_guidance_benchmark import benchmark_results
from rhai5_foundation_delays import native_rows, removal_history, segments
from vocabulary_outcomes import read as site_choices


def production_windows(rows, seats):
    """Count actual queue selections separately from Builder demand.

    Generic Offense is the queue's last unit search. A Builder selected
    there can appear even when nobody requested improvement work. Compare
    its incidence with the same 50-turn windows used for Service survival.
    Gold and Faith purchases share the item column but have no city name.
    """
    windows={t:Counter() for t in range(50,251,50)}
    streaks=Counter()
    for row in rows:
        if len(row)<7 or not row[1].isdigit() or int(row[1]) not in seats:
            continue
        turn,player,city,_,_,item,source=row[:7]
        if city in ('PURCHASE','FAITH PURCHASE') or not city:
            continue
        if not item.startswith(('BUILDING_','DISTRICT_','UNIT_','PROJECT_')):
            continue
        end=((int(turn)-1)//50+1)*50
        if end not in windows:
            continue
        counts=windows[end]
        counts['orders']+=1
        builder=item=='UNIT_BUILDER'
        counts['builders']+=int(builder)
        counts['generic_units']+=int(source=='Generic Offense')
        fallback=builder and source=='Generic Offense'
        counts['generic_builders']+=int(fallback)
        # Record repeated selections in one city within this window. A
        # single long build may consume several turns but counts only once.
        key=end,player,city
        streaks[key]=streaks[key]+1 if fallback else 0
        counts['third_or_later_in_a_row']+=int(streaks[key]>=3)
    return windows


def service_cohort(links,sites,start,end,sample=None):
    """Separate opportunities already open at the cutoff from later starts.

    Follow the physical seller plot and Service type through district ID,
    ownership and buyer changes. This measures whether that Quarter still
    delivers the Service. A second customer on the same turn is one active
    seller here. Keep ordinary per-link totals separate in the main report.
    """
    observed=set(range(start,end+1)) if sample is None else {t for t in sample if start<=t<=end}
    if start not in observed:
        return None
    history=defaultdict(set)
    unmapped=0
    for turn,player,seller,kind,_ in links:
        locations=sites.get((player,seller),())
        if len(locations)!=1:
            unmapped+=1
            continue
        history[next(iter(locations)),kind].add(turn)
    counts=Counter()
    for turns in history.values():
        role='existing' if start in turns else 'revived' if min(turns)<start else 'new'
        counts[role]+=len(turns & observed)-int(start in turns)
    opening=sum(start in turns for turns in history.values())
    return dict(opening=opening,closing=sum(end in turns for turns in history.values()) if end in observed else None,
                retained_turns=counts['existing'],missed_turns=opening*(len(observed)-1)-counts['existing'],
                revived_turns=counts['revived'],new_turns=counts['new'],unmapped_link_turns=unmapped)


def link_lifetimes(links, end, sample=None):
    """Account for every turn after each trading pair first operates.

    This uses the benchmark's exact link identity. A conquered Quarter can
    continue selling under a new owner in service_cohort while ending its
    former owner's link here. Only an observed return of that same link
    makes a gap temporary. The endpoint cannot tell us about later repairs.
    """
    # A surviving observer can return to the map after the last UI sample.
    # Use indices in the shared observation window for elapsed times. Keep
    # first_turn_sum in actual calendar turns for the opening comparison.
    observed=range(1,end+1) if sample is None else sorted({t for t in sample if 1<=t<=end})
    position={t:i for i,t in enumerate(observed)}
    histories=defaultdict(set)
    for turn,player,seller,kind,buyer in links:
        if turn in position:
            histories[kind,player,seller,buyer].add(turn)
    by_kind=defaultdict(Counter)
    for (kind,*_),turns in histories.items():
        first,last=min(turns),max(turns)
        by_kind[kind].update(links=1,first_turn_sum=first,active_turns=len(turns),
                             interrupted_turns=position[last]-position[first]+1-len(turns),
                             absent_after_last=len(observed)-1-position[last],active_at_end=int(last==end))
    if end not in position:
        for counts in by_kind.values():
            counts['active_at_end']=None
    return dict(sorted(by_kind.items()))


def service_sites_at_endpoint(lines, seats, endpoint, sample=None):
    """Separate slow starts from lost output at previously productive sites.

    The Service reader identifies districts within an owner. A conquest
    can give the same physical Quarter another owner and district ID. Keep
    the activity history, then count the damage once per physical plot.
    """
    sites=defaultdict(set)
    links=set()
    for line in lines:
        if 'CSC_QUARTER_WATCH_SITE\t' in line:
            fields=dict(kv.split('=',1) for kv in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split() if '=' in kv)
            if 'districtID' in fields:
                sites[int(fields['player']),int(fields['districtID'])].add(int(fields['plot']))
        elif 'CSC_MILESTONE_SERVICE_LINK\t' in line:
            turn,pid,_,_,kind,seller,buyer=line.split('CSC_MILESTONE_SERVICE_LINK\t',1)[1].split()
            if int(pid) in seats and 1<=int(turn)<=250 and (sample is None or int(turn) in sample):
                links.add((int(turn),int(pid),int(seller),kind,buyer))
    producers={(p,s) for _,p,s,_,_ in links}
    plots={next(iter(sites[key])) for key in producers if len(sites[key])==1}
    final={q['plot']:q for q in endpoint}
    return dict(through_200=sum(t<=200 for t,*_ in links),last_50=sum(t>200 for t,*_ in links),
                lifetimes=link_lifetimes(links,250,sample),
                cohorts={start:service_cohort(links,sites,start,start+50,sample) for start in (100,150,200)},
                last_active=max((t for t,*_ in links),default=None),owner_district_keys=len(producers),
                unresolved_keys=sum(len(sites[key])!=1 for key in producers),plots=sorted(plots),
                missing=sorted(plots-final.keys()),
                damaged=sorted(i for i in plots & final.keys() if final[i]['complete'] and not final[i]['ready']))


def workshop_building_orders(lines, seats, start, end):
    """Read RH_m023's independent treasury decisions from the v5.222 log.

    The mod records a localised city name on a purchase and a numeric city
    ID on a cancellation. Keep these events separate from city contracts.
    A reservation may outlive this window or be made more than once.
    """
    pattern=re.compile(r'RH_m023: ~0qo~(\d+) P(\d+) K(192|193|195|196) (BUILDING_\w+)\b')
    outcomes={'192':'reserved','193':'bought','195':'released','196':'failed'}
    events=[]
    counts={}
    for line in lines:
        match=pattern.search(line)
        if not match:
            continue
        turn,player,code,item=match.groups()
        if int(player) not in seats or not start<=int(turn)<=end:
            continue
        action=outcomes[code]
        event=dict(turn=int(turn),player=int(player),action=action,building=item)
        if code=='193':
            purchase=re.match(r' in (.+?) for (\d+)g\b',line[match.end():])
            if purchase:
                event.update(city=purchase[1],gold=int(purchase[2]))
        events.append(event)
        counts.setdefault(item,Counter())[action]+=1
    return dict(events=events,by_building=counts)


def production_change(before, after, seats):
    """Decompose the change in AI Production across two census dates.

    City IDs belong to a player. A conquest can give a city a new ID,
    so count entries and exits separately even inside the AI cohort.
    Match cities only within one run. Different policies can found
    different cities with the same numeric ID on the same map.
    """
    def cities(rows):
        result={}
        for kind,fields in rows:
            if kind!='CITY':
                continue
            owner,city,_,production,_=fields.split('\t')
            key=int(owner),int(city)
            if key[0] in seats:
                require(key not in result,'Repeated owner and city ID in census')
                result[key]=float(production)
        return result

    a,b=cities(before),cities(after)
    held=a.keys() & b.keys()
    lost=a.keys() - b.keys()
    gained=b.keys() - a.keys()
    return dict(retained=len(held),exits=len(lost),entries=len(gained),
                retained_before=sum(a[k] for k in sorted(held)),
                retained_after=sum(b[k] for k in sorted(held)),
                exit_production=sum(a[k] for k in sorted(lost)),
                entry_production=sum(b[k] for k in sorted(gained)))


def customer_history(folder, turns):
    """Track physical links by host across the common 25-turn snapshots.

    Stage alone groups Tailors' ordinary Market exchange with its Temple
    Service path. Keep each actual host type visible. A Quarter can appear
    under several hosts, or at many snapshots, but counts once per host/gate.
    Check coincident states before deduplicating. A working Temple in one
    census and a Tailor twenty-five turns later need not have traded.
    """
    seats = set(load(folder/'source.json')['original_ai'])
    groups = {}
    for turn in turns:
        for quarter in quarter_rows(folder/f'full-census-{turn}.json'):
            if quarter['player'] not in seats:
                continue
            site = (quarter['player'],quarter['city'],quarter['plot'])
            supply = {kind for _,kind,_,working in quarter['materials'] if working=='true'}
            producers = {stage for stage,_,status in quarter['producers'] if status=='2'}
            for _,stage,host,ready,status in customer_coverage(quarter)['confirmed']:
                key = (quarter['profile'],stage,host)
                gates = groups.setdefault(key,dict(adjacent=set(),operating_districts=set(),
                                                   supplied_pair=set(),first_producer=set(),
                                                   stage_producer=set(),working_customer=set(),
                                                   buyer_and_first_producer=set(),both_buildings=set()))
                gates['adjacent'].add(site)
                if not quarter['ready'] or ready!='true':
                    continue
                gates['operating_districts'].add(site)
                if 'BASE' not in supply:
                    continue
                if stage=='4' and 'SPEC' not in supply:
                    continue
                gates['supplied_pair'].add(site)
                if '2' in producers:
                    gates['first_producer'].add(site)
                if stage in producers:
                    gates['stage_producer'].add(site)
                if status=='2':
                    gates['working_customer'].add(site)
                    if '2' in producers:
                        gates['buyer_and_first_producer'].add(site)
                    if stage in producers:
                        gates['both_buildings'].add(site)
    return [dict(quarter=key[0],stage=int(key[1]),host=key[2],
                 **{gate:len(sites) for gate,sites in gates.items()})
            for key,gates in sorted(groups.items())]


def mature_stage4_sites(history, seats):
    """Count distinct owner/plots. Test supply and host in the same census."""
    groups={key:set() for key in ('operating','owned_both','working_both','host','working_both_with_host')}
    for sites in history:
        for q in sites:
            if q['player'] not in seats or not q['ready'] or (q['population'] or 0)<10:
                continue
            site=(q['player'],q['plot'])
            groups['operating'].add(site)
            owned={kind for _,kind,_,_ in q['materials']}
            working={kind for _,kind,_,works in q['materials'] if works=='true'}
            host=any(stage=='4' and ready=='true' for _,stage,_,ready,_ in customer_coverage(q)['confirmed'])
            if {'BASE','SPEC'}<=owned:
                groups['owned_both'].add(site)
            if host:
                groups['host'].add(site)
            if {'BASE','SPEC'}<=working:
                groups['working_both'].add(site)
                if host:
                    groups['working_both_with_host'].add(site)
    return {key:len(sites) for key,sites in groups.items()}


def parity(groups):
    results = {}
    totals = {arm:{'total':0,'non_storekeeper':0,'without_base':0} for arm in ('control','treatment','standalone')}
    versions = {}
    for control,treatment,standalone in groups:
        seed = str(load(control/'protocol.json')['seed'])
        require(seed not in results, 'Each seed counts once')
        # Use the same Service and clean clock intervals for all three arms.
        # The comparison validates the separate opening used by standalone.
        comparison = benchmark_results([control,treatment],standalone_lite_reference=standalone)
        census_turns = [turn for turn in range(25,251,25) if all(
            (arm/f'full-census-{turn}.json').is_file() for arm in (control,treatment,standalone))]
        comparison['common_customer_censuses'] = census_turns
        results[seed] = comparison
        comparison['roles'] = {}
        for role,folder in [('control',control),('treatment',treatment),('standalone',standalone)]:
            data = load(folder/'protocol.json')
            # New releases stage a manifest and three ModBuddy files.
            # Earlier trials combined their policy into the connector
            # and the main script. Compare all the inputs for either form.
            version = (data['gameplay_sha256'],data['active_sha256'],data.get('lite_release'))
            require(versions.setdefault(role,version)==version, f'{role} policy differs between seeds')
            arm = comparison['arms'][folder.name]
            arm['customer_history_by_host'] = customer_history(folder,census_turns)
            # Compare the economic path against the incidence of physical
            # damage. A final census alone can hide a late empire collapse.
            arm['economic_history']={}
            late_quarters=[]
            for turn in census_turns:
                path=folder/f'full-census-{turn}.json'
                rates,_=economy(path)
                sites=quarter_rows(path)
                if turn>=125:
                    late_quarters.append(sites)
                arm['economic_history'][turn]=dict(rates,
                    operating_quarters=sum(q['ready'] for q in sites),
                    damaged_quarters=sum(q['complete'] and not q['ready'] for q in sites))
            seats=set(load(folder/'source.json')['original_ai'])
            arm['mature_stage4_sites']=mature_stage4_sites(late_quarters,seats)
            # Late wars and damage can dominate a single endpoint. Compare
            # the same city cohort before and after the final 25 turns.
            if 225 in census_turns and 250 in census_turns:
                arm['late_production_change']=production_change(
                    census(folder/'full-census-225.json',225)['rows'],
                    census(folder/'full-census-250.json',250)['rows'],seats)
            arm['production_windows']=production_windows(
                native_rows(segments(folder,251),'AI_CityBuild.csv'),seats)
            with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
                arm['service_sites']=service_sites_at_endpoint(lines,seats,quarter_rows(folder/'full-census-250.json'),
                                                              set(comparison['common_service_turns']))
            for name,stats in arm['services'].items():
                c=arm['service_sites']['lifetimes'][name]
                require(c['active_turns']==stats['active_chain_turns'] and
                        c['interrupted_turns']+c['absent_after_last']==stats['inactive_turns_after_activation'],
                        'Service lifetime differs from the common benchmark window')
            decisions = site_choices(folder)
            arm['center_at_foundation'] = decisions['center_at_foundation']
            arm['customer_placement'] = decisions['customer_placement']
            if role in ('control','treatment'):
                with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
                    arm['workshop_building_orders']=workshop_building_orders(lines,seats,1,250)
                    lines.seek(0)
                    arm['workshop_removals']=removal_history(lines,seats)
                outcomes=defaultdict(Counter)
                for row in decisions['records']:
                    if int(row['player']) in seats:
                        for choice in row.get('rhai5_choices',[]):
                            if choice['outcome'] in ('quarter_on_target','quarter_elsewhere'):
                                outcomes[row['district']][choice['outcome']]+=1
                arm['same_type_choices_by_quarter']=dict(outcomes)
                arm['positive_offer_placement_choices'] = decisions['positive_offer_placement_choices']
                arm['positive_offer_rivals'] = [
                    dict(city=row['name'],player=row['player'],offered=row['district'],target=row['plot'],
                         review_turn=row['turn'],gain=row['gain'],winner=choice)
                    for row in decisions['records'] for choice in row.get('rhai5_choices',[])
                    if choice['outcome']!='quarter_on_target']
                arm['districts_consuming_positive_targets'] = decisions['districts_consuming_positive_targets']
                arm['foundations_before_first_recorded_review'] = decisions['before_first_review']
                arm['shared_quarter_targets'] = decisions['shared_quarter_targets']
                arm['next_slot_choices'] = decisions['next_slot_choices']
                arm['foundation_supply'] = decisions['foundation_supply']
                if data.get('rhai5_established_customer'):
                    arm['established_customer_only_offers'] = decisions['established_customer_only_offers']
                    arm['established_customer_only_positive_reads'] = decisions['established_customer_only_positive_reads']
            require(arm['endpoint_turn']==250 and load(folder/'preferences-restored.json')['verified'],
                    'Use completed turn-250 runs with restored settings')
            comparison['roles'][role] = folder.name
            totals[role]['total'] += arm['active_chain_turns']
            totals[role]['non_storekeeper'] += arm['non_storekeeper_service_turns']
            totals[role]['without_base'] += arm['no_usable_owned_base_at_foundation']
    ratios = {}
    for metric in ('total','non_storekeeper'):
        target = totals['standalone'][metric]
        ratios[metric] = totals['treatment'][metric]/target if target else None
    return dict(pooled=totals,share_of_standalone=ratios,seeds=results)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed-arms',nargs=3,action='append',type=Path,required=True,
                        metavar=('RHAI5_CONTROL','RHAI5_TREATMENT','STANDALONE_LITE'))
    parser.add_argument('--output',type=Path,help='Save the detailed per-seed and pooled comparisons')
    args = parser.parse_args()
    result = parity(args.seed_arms)
    if args.output:
        write_json(args.output,result)
    print(json.dumps({key:value for key,value in result.items() if key!='seeds'},indent=2))
