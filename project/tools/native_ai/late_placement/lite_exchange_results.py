"""Follow Lite layout proposals to physical foundations and operating pairs.

The unit of analysis is a continuous spell of planning one missing district
in a city. Changing the supplier or reissuing a clue keeps the spell. A
foundation that changes the missing side starts a new spell. Several spells
can lead to the same pair, so count Service turns only once per actual link.
"""
import argparse
from collections import Counter, defaultdict
import json
from math import gcd
from pathlib import Path
from statistics import mean

from vocabulary_outcomes import opening_geography
from lite_workshop_slots import WorkshopSlots


def layout_handoffs(spells, attributed):
    """Follow a saved two-site plan across the change of missing district.

    Count continuous attempts, including a new attempt on a reused tile.
    Require the same player, planning city, first turn, seller and both
    typed footprints. Another city independently discovering the pair later
    is useful, but cannot demonstrate continuity of this city's plan.
    """
    counts = defaultdict(Counter)
    pending = {}
    for row in spells:
        identity = row['key'][:-1]  # Only the missing side may change.
        if row['step'] == 'layout':
            if row['outcome'] in ('exact_customer', 'exact_quarter'):
                first = row['outcome'][6:]
                counts[first]['first_foundations'] += 1
                pending[identity] = (first, row['decision']['pos'])
            continue
        if identity not in pending:
            continue
        first, pos = pending[identity]
        if row['first'] <= pos or row['step'] == first:
            continue
        del pending[identity]
        group = counts[first]
        group['same_plan'] += 1
        group['second_cue'] += row[row['step'] + '_cued']
        if row['outcome'] == 'exact_' + row['step']:
            group['both_founded'] += 1
            start = row['decision']['turn']
            plots = (row['player'], row['source'], row['target'])
            if any(link[0] >= start and link[1:4] == plots for link in attributed):
                group['later_service'] += 1
    return dict(counts)


def physical_handoffs(spells, observations, neighbors, links, resolved):
    """Follow actual investments even when a plan expires or changes plots.

    An adjacent replacement can still deliver the original Service. Anchor
    on the first district's owner and handle until that plot changes hands
    or gets a new district. Count operating links once per turn, even when
    multiple reviews or plans referred to the same pair.
    """
    counts=defaultdict(Counter)
    for row in spells:
        if row['step']!='layout' or row['outcome'] not in ('exact_quarter','exact_customer'):
            continue
        first=row['decision']
        anchor=first['plot']
        owner=first['player']
        quarter_first=row['outcome']=='exact_quarter'
        target=row['target'] if quarter_first else row['source']
        kind=row['host'] if quarter_first else row['quarter']
        group=counts['quarter' if quarter_first else 'customer']
        group['starts']+=1
        found={}
        completed=set()
        stop=float('inf')
        for event in observations:
            if event['pos']<=first['pos']:
                continue
            plot=event['plot']
            if plot==anchor and (event['player'],event['handle'])!=(owner,first['handle']):
                stop=event['pos']
                break
            if event['player']!=owner or event['district']!=kind:
                continue
            if plot!=target and plot not in neighbors.get(anchor,()):
                continue
            if event['event']=='foundation':
                found[plot]=event['pos']
            if plot in found and event['complete']:
                completed.add(plot)
        if not found:
            continue
        group['second_founded']+=1
        group['original_plot' if target in found else 'alternate_only']+=1
        if completed:
            group['second_completed']+=1
        operating=set()
        for pos,turn,pid,q,h,service in links:
            a,b=(q,h) if quarter_first else (h,q)
            if pid==owner and a==anchor and b in found and found[b]<pos<stop and turn in resolved:
                operating.add((turn,q,h,service))
        if operating:
            group['operated']+=1
            group['service_turns']+=len(operating)
    return dict(counts)


def analyse(lines, neighbors, indices=None, width=None):
    slots = WorkshopSlots(width) if width else None
    names, live, by_id, current = dict(indices or {}), {}, {}, {}
    observations, spells, links = [], [], []
    customer_cues, quarter_cues, resolved = set(), set(), set()
    shortlist,opening_reads=Counter(),Counter()
    waiting_for_review, loss_delays = {}, []
    proposed,issued={},{}
    # A preference saved on the city can coexist with a much larger
    # positive cue for another industry. Compare the next actual foundation
    # against both proposals as of the most recent review, in log order.
    offers, next_choice = defaultdict(dict), {}
    competing = defaultdict(Counter)
    micros = defaultdict(int)
    last_review = 0
    for pos, line in enumerate(lines):
        # Gameplay and PlotInfo can both report a decision turn. Preserve
        # actual log order for a foundation and review on the same turn.
        tag, *parts = line.rstrip().split('\t')
        tag = tag.split(': ')[-1]
        if slots:
            slots.record(pos, line, tag, parts)
        if tag in ('CSC_LOCAL_CUE_FAULT', 'CSC_QUARTER_WATCH_FAULT', 'CSC_MILESTONE_SERVICE_FAULT'):
            raise ValueError(line)
        if tag == 'CSC_LOCAL_CUE_LUA_MICROS':
            micros[int(parts[0])] += int(parts[1])
        elif tag == 'CSC_QUARTER_WATCH_DISTRICT_INDEX':
            f = dict(k.split('=', 1) for k in parts)
            names[int(f['index'])] = f['districtType']
        elif tag == 'CSC_LITE_OPENING_LIMIT':
            t,p,c,_,used=map(int,parts)
            shortlist['discarded']+=1
            opening_reads[t,p,c]+=24-used
        elif tag == 'CSC_LITE_OPENING_RANK':
            t,p,c,ix,old,new,host,plot,value,reads=map(int,parts)
            shortlist['comparisons']+=1
            opening_reads[t,p,c]+=reads
            if old!=new:
                shortlist['changed_leader']+=1
                proposed.setdefault((t,p,c),{})[names[ix]]=new
        elif tag == 'CSC_LOCAL_CUE_REVIEW':
            t,p,c=map(int,parts[:3])
            if (p,c) in waiting_for_review:
                loss_delays.append(t-waiting_for_review.pop((p,c)))
            last_review = max(last_review, t)
            offers.pop((t,p,c), None)
            if (p,c) in next_choice and next_choice[p,c][0]!=t:
                del next_choice[p,c]
            # The signed solver can choose a different site, then a
            # competing exchange may withdraw the whole bundle. Attribute
            # only the final published target until this city's next pass.
            if shortlist:
                issued[p,c]={}
                for kind,plot in proposed.pop((t,p,c),{}).items():
                    if (t,p,c,kind,plot) in quarter_cues:
                        issued[p,c][kind]=plot
                        shortlist['changed_leader_cued']+=1
        elif tag == 'CSC_VOCAB_SITE' and int(parts[6]) > 0:
            quarter_cues.add((*map(int, parts[:3]), parts[4], int(parts[5])))
            offers[tuple(map(int,parts[:3]))][parts[4]]=int(parts[5])
        elif tag == 'CSC_LITE_EXCHANGE_WITHHELD':
            quarter_cues.discard((*map(int, parts[:3]), parts[3], int(parts[4])))
            offers[tuple(map(int,parts[:3]))].pop(parts[3],None)
        elif tag in ('CSC_LIGHT_CUSTOMER', 'CSC_LITE_CUSTOMER_INVESTMENT',
                     'CSC_LITE_STANDING_CUSTOMER', 'CSC_LITE_SERVICE_SITE_PATTERN'):
            customer_cues.add((*map(int, parts[:3]), parts[3], int(parts[4])))
        elif tag == 'CSC_QUARTER_WATCH_SUPPLIER_LOSS':
            f = dict(k.split('=', 1) for k in parts if '=' in k)
            if f.get('class') == 'base' and f.get('lastDeposit') == 'true':
                # The observer's timestamp is when it first sees the loss.
                # One physical supplier can invalidate two cities' plans.
                # Join each to its next completed review, including when
                # the planner withdraws the offer in that very review.
                owner, source, supplier, turn = (int(f[k]) for k in ('player','quarter','supplier','turn'))
                for key, plan in live.items():
                    if (key[0] == owner and plan['step'] == 'customer' and
                            plan['source'] == source and plan['supplier'] == supplier):
                        waiting_for_review.setdefault(key,turn)
        elif tag == 'CSC_LITE_EXCHANGE_END':
            t, p, c = map(int, parts[:3])
            next_choice.pop((p,c),None)
            old = live.pop((p, c), None)
            if old:
                old.update(end=t, stop=pos)
        elif tag == 'CSC_LITE_EXCHANGE':
            t, p, c, since, seller, q, source, h, target, supplier = map(int, parts[:10])
            step = parts[-1]
            key = p, c, since, seller, q, source, h, target, step
            old = live.get((p, c))
            if not old or old['key'] != key:
                if old:
                    old.update(end=t, stop=pos)
                old = dict(key=key, start=t, first=pos, stop=None, end=None, player=p, city=c,
                           quarter=names[q], host=names[h], source=source, target=target,
                           step=step, reviews=0, quarter_cued=False, customer_cued=False)
                live[p, c] = old
                spells.append(old)
            old['reviews'] += 1
            old['supplier'] = supplier
            old['quarter_cued'] |= (t, p, c, names[q], source) in quarter_cues
            old['customer_cued'] |= (t, p, c, names[h], target) in customer_cues
            rivals = {d:i for d,i in offers[t,p,c].items() if d != names[q]}
            next_choice.pop((p,c),None)
            if rivals:
                competing[step]['reviews']+=1
                next_choice[p,c]=(t,old,rivals)
        elif tag in ('CSC_QUARTER_WATCH_SITE', 'CSC_QUARTER_WATCH_OTHER_DISTRICT'):
            f = dict(k.split('=', 1) for k in parts if '=' in k)
            p, c, ix, plot, did, t = (int(f[k]) for k in ('player','city','district','plot','districtID','turn'))
            # A capture changes the owner and district handle. Do not join
            # later Service effects to the displaced owner's old proposal.
            if plot in current and current[plot] != (p, did):
                by_id.pop(current[plot], None)
            by_id[p, did] = plot
            current[plot] = p, did
            if f['event']=='foundation' and (p,c) in next_choice:
                _, plan, rivals = next_choice.pop((p,c))
                step = plan['step']
                if rivals.get(names[ix])==plot:
                    outcome='other_quarter_exact'
                elif ((step!='customer' and (names[ix],plot)==(plan['quarter'],plan['source']))
                      or (step!='quarter' and (names[ix],plot)==(plan['host'],plan['target']))):
                    outcome='plan_exact'
                else:
                    outcome='elsewhere'
                competing[step][outcome]+=1
            if f['event']=='foundation' and issued.get((p,c),{}).pop(names[ix],None)==plot:
                shortlist['founded_on_revised_cue']+=1
            observations.append(dict(pos=pos, turn=t, player=p, city=c, plot=plot, handle=did, district=names[ix],
                                     event=f['event'], complete=f.get('complete') == 'true'))
        elif tag == 'CSC_MILESTONE_SERVICE_LINK':
            t, p, _, _, service, seller, customer = parts
            p = int(p)
            source, target = by_id.get((p, int(seller))), by_id.get((p, int(customer)))
            if source is not None and target is not None:
                links.append((pos, int(t), p, source, target, service))
        elif tag == 'CSC_MILESTONE_SERVICE_END' and int(parts[2]) == 0:
            resolved.add(int(parts[0]))

    # One row per spell. Identify the first district using the desired
    # footprint, any alternate adjacency and the next city investment.
    # The latter can coexist with a later success on another district slot.
    outcomes = defaultdict(Counter)
    lost_to = defaultdict(Counter)
    attributed = set()
    for s in spells:
        p, c, source, target = s['player'], s['city'], s['source'], s['target']
        step = s['step']
        missing = {source: s['quarter'], target: s['host']}
        if step == 'customer':
            del missing[source]
        if step == 'quarter':
            del missing[target]
        stop = s['stop'] if s['stop'] is not None else float('inf')
        events = [o for o in observations if s['first'] < o['pos'] < stop and o['event']=='foundation']
        s['next_city_district'] = next((o['district'] for o in events if
                                       o['player']==p and o['city']==c), None)
        result = 'revised' if s['stop'] is not None else 'open'
        for o in events:
            plot = o['plot']
            if plot in missing:
                if o['player'] == p and o['district'] == missing[plot]:
                    result = 'exact_quarter' if plot == source else 'exact_customer'
                else:
                    result = 'footprint_lost'
                    lost_to[step][o['district']] += 1
            elif o['player']==p and o['district'] in missing.values():
                anchor = source if o['district']==s['host'] else target
                if step != 'layout' and plot in neighbors.get(anchor, ()):
                    result = 'alternate_adjacent'
                elif o['city'] == c and step != 'layout' and anchor in neighbors:
                    result = 'same_type_elsewhere'
                else:
                    continue
            else:
                continue
            s['decision'] = o
            s['delay'] = o['turn']-s['start']
            break
        s['outcome'] = result
        counts = outcomes[step]
        counts['spells'] += 1
        counts[result] += 1
        counts['with_customer_cue'] += s['customer_cued']
        counts['with_quarter_cue'] += s['quarter_cued']
        counts['spans_reviews'] += s['reviews'] > 1
        counts['next_district_seen'] += s['next_city_district'] is not None
        # A chain might take many turns to open after the plan has moved
        # on. Include those turns and deduplicate reissued intentions.
        for pos, t, owner, q, h, service in links:
            if pos > s['first'] and (owner,q,h)==(p,source,target) and t in resolved:
                attributed.add((t, p, q, h, service))
    if shortlist:
        shortlist['extra_previews']=sum(opening_reads.values())
        shortlist['max_extra_per_city_turn']=max(opening_reads.values(),default=0)
    return dict(last_review=last_review, by_step=dict(outcomes), lost_to=dict(lost_to),
                last_base_review=dict(delays=loss_delays, pending=len(waiting_for_review)),
                workshop_slots=slots.report(spells, observations, neighbors, names) if slots and slots.starts else None,
                layout_handoffs=layout_handoffs(spells, attributed),
                physical_handoffs=physical_handoffs(spells,observations,neighbors,links,resolved),
                competing_quarter_cues=dict(competing),
                opening_shortlist=dict(shortlist),
                exact_service_turns=Counter(row[-1] for row in attributed),
                exact_service_links=len({row[1:] for row in attributed}),
                ordinary_district_records=sum(not o['district'].startswith('DISTRICT_CSC_') for o in observations),
                # Civ can expose a whole-second clock. Report the observed
                # sampling increment and suppress a misleading worst turn
                # when the timer resolves no better than a 100 ms tick.
                sampled_guidance_ms=dict(turns=len(micros), mean=mean(micros.values())/1000,
                                         increment=gcd(*micros.values())/1000,
                                         maximum=max(micros.values())/1000
                                         if 0 < gcd(*micros.values()) < 100000 else None) if micros else None,
                spells=spells)


def read(folder):
    geography = next((data for parent in (folder, *folder.parents[:3])
                      if (data := opening_geography(parent))), None)
    neighbors = {p['index']:set(p['neighbors']) for p in geography['plots']} if geography else {}
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as f:
        # A reloaded save can publish plans before the controller installs
        # its observer. Only the district dictionary is static. Replay all
        # placements, changes of owner and signals in original log order.
        names={}
        for line in f:
            if 'CSC_QUARTER_WATCH_DISTRICT_INDEX\t' in line:
                data=line.split('CSC_QUARTER_WATCH_DISTRICT_INDEX\t',1)[1]
                fields=dict(k.split('=',1) for k in data.split())
                names[int(fields['index'])]=fields['districtType']
        f.seek(0)
        return analyse(f,neighbors,names,geography.get('width') if geography else None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--details',action='store_true')
    parser.add_argument('--compare-buildings',type=Path,metavar='SECOND_DELIVERY',
                        help='Follow forecasts, contracts, purchases and actual Service effects from paired pins')
    args = parser.parse_args()
    if args.compare_buildings:
        from rhai5_saved_building_replay import compare
        left,right=args.folder.resolve(),args.compare_buildings.resolve()
        if left.parent!=right.parent or left==right:
            parser.error('Choose two different delivery folders in the same replay window')
        report=compare(left.parent,(left.name,right.name),delivery=True)
        if not args.details:
            # Keep both versions of every observed local offer. A city
            # can select the same building without a signal in one arm.
            rows=report['building_comparisons']
            offered={(r['player'],r['city_id'],r['building']) for r in rows if r['live_forecasts']}
            report['building_comparisons']=[dict(
                arm=r['arm'],player=r['player'],city=r['city'],building=r['building'],
                first_forecast=min(r['live_forecasts'],default=None),submissions=r['submissions'],
                purchases=r['purchases'],cancelled=r['cancelled_dates'],
                selections=[x[:3] for x in r['selected_items'] if x[1]==r['building']],
                first_operating=next(iter(r['operating_dates']),None))
                for r in rows if (r['player'],r['city_id'],r['building']) in offered]
        print(json.dumps(report,indent=2))
        raise SystemExit
    report = read(args.folder)
    if not args.details:
        report.pop('spells')
    print(json.dumps(report,indent=2))
