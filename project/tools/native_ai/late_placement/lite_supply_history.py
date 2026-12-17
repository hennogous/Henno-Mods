"""Read the standalone Lite supply ledger after a benchmark closes.

All inputs come from the passive Quarter watcher and recorded Service links.
Count decisions on physical tiles separately from the Quarters they affect.
A harvest or district identifies a decision to investigate. Its affordability
and alternatives still need the corresponding native orders or replay.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path

from driver import load
from lightweight_results import supplier_tile_state


def events(lines, seats):
    """Use consecutive turns of the same ownership stint, including across reloads."""
    districts, harvests, foundations, current = {}, set(), {}, {}
    episodes, missing = [], {}
    deposits = []
    active, readings = defaultdict(set), set()
    for line in lines:
        if 'CSC_MILESTONE_SERVICE_END\t' in line:
            turn, _, unreadable = line.split('CSC_MILESTONE_SERVICE_END\t', 1)[1].split()
            if int(unreadable) == 0:
                readings.add(int(turn))
            continue
        if 'CSC_MILESTONE_SERVICE_LINK\t' in line:
            turn, pid, _, stage, service, producer, customer = line.split('CSC_MILESTONE_SERVICE_LINK\t', 1)[1].split()
            # Stage 2/3 are Base-only. A missing Specialty cannot explain
            # their interruption even when both classes go down together.
            identity = (int(pid), producer, service, customer)
            active[int(turn), 'base'].add(identity)
            if stage == '4':
                active[int(turn), 'specialty'].add(identity)
            continue
        if 'CSC_QUARTER_WATCH_' not in line:
            continue
        event, _, tail = line.split('CSC_QUARTER_WATCH_', 1)[1].partition('\t')
        if event not in ('DISTRICT_INDEX', 'SITE', 'SUPPLIER_LOSS', 'SUPPLIER_ONLINE', 'HARVEST'):
            continue
        row = dict(part.split('=', 1) for part in tail.strip().split('\t') if '=' in part)
        if event == 'DISTRICT_INDEX':
            districts[row['index']] = row['districtType']
            continue
        pid, turn = int(row['player']), int(row['turn'])
        if event == 'SITE':
            plot = int(row['plot'])
            key = pid, plot, row['districtID']
            old = current.get(plot)
            if old and (old != key or row['event'] == 'ownership-change'):
                if old in foundations:
                    foundations[old].setdefault('ended', turn)
                for material in ('base', 'specialty'):
                    gap = missing.pop((old, material), None)
                    if gap:
                        gap['until'] = turn
            current[plot] = key
            if pid in seats and row['event'] == 'foundation':
                foundations.setdefault(key, dict(turn=turn, base=int(row['base']),
                                                 specialty=int(row['spec']), industry=row['quarterType']))
            continue
        if pid not in seats:
            continue
        if event == 'HARVEST':
            harvests.add((pid, int(row['plot']), turn))
            continue
        key = current.get(int(row['quarter']))
        if not key or key[0] != pid or row.get('districtID', key[2]) != key[2]:
            continue
        material = row['class']
        supplier = int(row['supplier'])
        k = key, material
        if event == 'SUPPLIER_ONLINE':
            gap = missing.get(k)
            if gap and turn > gap['down'] and gap.get('back', turn) == turn:
                gap['back'] = turn
                gap['returned_plots'].add(supplier)
            continue
        if row['lastWorking'] == 'true':
            # If multiple suppliers failed together they share a single
            # downtime clock. Retain all of their plot IDs for the repair.
            gap = missing.get(k)
            if not gap or gap['down'] != turn:
                if gap:
                    gap['until'] = turn
                gap = dict(key=key, material=material, down=turn, lost_plots=set(),
                           returned_plots=set(), states=set())
                missing[k] = gap
                episodes.append(gap)
            gap['lost_plots'].add(supplier)
            gap['states'].add(supplier_tile_state(row))
        if row['lastDeposit'] == 'true' and key in foundations and 'ended' not in foundations[key]:
            deposits.append((key, material, turn, supplier, row))

    # Join at the end. The harvest can be recorded after the supply sample
    # on the very same turn. District indices depend on the loaded package.
    # One uninterrupted exchange can depend on both classes. Keep the
    # class-specific evidence here. Totals across classes must deduplicate
    # by turn, owner, producer, Service and recipient.
    history = defaultdict(list)
    for (turn, material), links in active.items():
        if turn in readings:
            for identity in links:
                history[material, identity].append(turn)
    losses = []
    for key, material, turn, supplier, row in deposits:
        cause = supplier_tile_state(row)
        if cause != 'ownership_changed':
            if int(row.get('wonderAfter', -1)) >= 0:
                cause = 'DISTRICT_WONDER'
            elif cause == 'district_on_tile':
                cause = districts.get(row['district'], 'DISTRICT_UNKNOWN')
            elif cause == 'resource_changed_or_removed' and any(
                    (key[0], supplier, t) in harvests for t in (turn-1, turn)):
                cause = 'harvest'
        pid, _, producer = key
        operated = any(m == material and link[:2] == (pid, producer)
                       and any(foundations[key]['turn'] <= t < turn for t in turns)
                       for (m,link), turns in history.items())
        losses.append(dict(key=key, material=material, turn=turn, supplier=supplier, operated=operated,
                           cause=cause, decision=cause == 'harvest' or cause.startswith('DISTRICT_')))
    for gap in episodes:
        pid, _, producer = gap['key']
        previous = active[gap['down']-1, gap['material']]
        stopped = previous - active[gap['down'], gap['material']]
        # A partial log can end between the supply and Service readings.
        # Missing output on that turn cannot count as a broken link.
        gap['links_interrupted'] = None
        if {gap['down']-1, gap['down']} <= readings:
            # A repaired plot can feed a different buyer. Count only the
            # first observed return of the original link before a second
            # outage or capture. A missing input reading cannot establish
            # a repair even if the Service later reappears.
            links = []
            for link in sorted(stopped):
                if link[:2] != (pid, producer):
                    continue
                restored = min((t for t in history[gap['material'],link]
                                if 'back' in gap and t >= gap['back'] and
                                ('until' not in gap or t < gap['until'])), default=None)
                links.append(dict(service=link[2], customer=link[3], restored=restored))
            gap['links_interrupted'] = len(links)
            gap['links'] = links
        for k in ('lost_plots', 'returned_plots', 'states'):
            gap[k] = sorted(gap[k])
        if 'back' in gap:
            gap['delay'] = gap['back'] - gap['down']
            gap['same_plot'] = bool(set(gap['lost_plots']).intersection(gap['returned_plots']))
    # Keep an activation clock per founding owner and required input. A captured Quarter may
    # continue trading for someone else without vindicating the original
    # plan. Every stage uses Base, so that one series covers every Service.
    for (pid, _, producer), entry in foundations.items():
        for material in ('base', 'specialty'):
            entry['first_'+material] = min(
                (t for (m,link), turns in history.items() if m == material and link[:2] == (pid, producer)
                 for t in turns if t >= entry['turn'] and ('ended' not in entry or t < entry['ended'])),
                default=None)
    return foundations, losses, episodes


def window(foundations, losses, material, end, duration=None):
    """Original owners only. Report incomplete ownership windows separately."""
    eligible = {k: v for k, v in foundations.items() if not duration or v['turn']+duration-1 <= end}
    exposed = {k for k, v in eligible.items() if v[material]}
    censored = {k for k in exposed if eligible[k].get('ended', end+1) <=
                (eligible[k]['turn']+duration-1 if duration else end)}
    first = {}
    for row in losses:
        key = row['key']
        if key not in exposed or row['material'] != material or row['turn'] > end:
            continue
        if duration and row['turn'] >= eligible[key]['turn']+duration:
            continue
        first.setdefault(key, row['turn'])
    # Two rival actions can remove the last two deposits on one turn.
    # Preserve both actions, but score only one affected foundation.
    rows = [r for r in losses if r['material'] == material and first.get(r['key']) == r['turn']]
    actions = [r for r in rows if r['decision']]
    affected = {r['key'] for r in actions}
    first_link = 'first_'+material
    operating = {k for k, v in eligible.items() if v.get(first_link) is not None
                 and v[first_link] <= end and (not duration or v[first_link] < v['turn']+duration)}
    return dict(foundations=len(eligible), exposed=len(exposed), started_without=len(eligible)-len(exposed),
                operated=len(operating), operated_with_initial_input=len(operating & exposed),
                operated_with_backup=sum(eligible[k][material] > 1 for k in operating),
                multiple=sum(v[material] > 1 for v in eligible.values()),
                ownership_ended_before_loss=len(censored - first.keys()),
                lost=len(first), lost_to_decisions=len(affected),
                previously_operating=len({r['key'] for r in actions if r['operated']}),
                physical_decisions=len({(r['turn'], r['supplier']) for r in actions}),
                by_cause=dict(Counter(r['cause'] for r in rows)),
                decision_rate=len(affected)/len(exposed) if exposed else None)


def service_gaps(episodes):
    """Count each interrupted exchange once, including a dual Stage 4 loss."""
    returns = {}
    for gap in episodes:
        for link in gap.get('links', []):
            key = (gap['down'], gap['key'], link['service'], link['customer'])
            returns.setdefault(key, []).append(link['restored'])
    # A joint outage requires credible restoration of both inputs. Use the
    # later return when the two feeds come back on different readings.
    delays = sorted(max(turns)-key[0] for key, turns in returns.items() if None not in turns)
    return dict(interrupted=len(returns), resumed=len(delays), delays=delays)


def industry_outcomes(foundations, losses, episodes, end):
    """Split early investment from later attrition in the Online T250 study.

    An early start here has a viable owned deposit at foundation. Activation
    uses the founding player's first observed Service on this Quarter, even
    if the deposit was obtained later. Measure a lost last input separately
    from the exchange outages it caused, since one can affect several buyers.
    """
    result = {}
    for industry in sorted({q['industry'] for q in foundations.values()}):
        rows = {k:q for k,q in foundations.items() if q['industry']==industry}
        base = window(rows, losses, 'base', end)
        gaps = service_gaps([x for x in episodes if x['key'] in rows])
        result[industry] = dict(
            starts=len(rows), supplied=base['exposed'], operated=base['operated'],
            supplied_starts_by_100=sum(q['turn']<=100 and q['base']>0 for q in rows.values()),
            operated_by_150=sum(q['first_base'] is not None and q['first_base']<=150
                                for q in rows.values()),
            last_base_decisions=base['lost_to_decisions'],
            already_operated=base['previously_operating'],
            interruptions=gaps['interrupted'], resumed=gaps['resumed'])
    return result


def base_exposure(episodes, losses, end):
    """Rank interruptions by the time the original links lacked working Base.

    Unlike a simple deposit-loss count, this gives a long-running exchange
    and several simultaneous customers appropriate weight. This is exposure,
    not a forecast of the turns a fix would recover. The seller, recipient
    or city might have stopped trading for another reason in the meantime.
    """
    affected = defaultdict(list)
    for row in losses:
        if row['material']=='base' and row['decision']:
            affected[row['key']].append(row)
    grouped = {}
    for gap in episodes:
        if gap['material']!='base' or not gap.get('links') or gap['down']>end:
            continue
        # Crop at the first return, ownership change or next independent
        # outage. Count a later harvest only if it removed this same input
        # before any restoration. Preserve both clocks in the result.
        until = min(end+1, gap.get('back',end+1), gap.get('until',end+1))
        plots = tuple(sorted(gap['lost_plots']))
        player,quarter,_ = gap['key']
        key = player,gap['down'],plots
        entry = grouped.setdefault(key,dict(player=player,down=gap['down'],plots=list(plots),
                                            actions=set(),quarters=set(),links=0,turns=0))
        entry['quarters'].add(quarter)
        entry['links'] += len(gap['links'])
        entry['turns'] += len(gap['links'])*(until-gap['down'])
        for r in affected[gap['key']]:
            if gap['down']<=r['turn']<until and r['supplier'] in plots:
                entry['actions'].add((r['turn'],r['supplier'],r['cause']))
    rows = []
    for key in sorted(grouped):
        entry = grouped[key]
        # If two deposits go down together one exchange has one clock.
        # Keep the group separate from a single plot serving two Quarters.
        entry['quarters'] = sorted(entry['quarters'])
        entry['actions'] = sorted(entry['actions'])
        rows.append(entry)
    return rows


def base_bottlenecks(quarters, seats, foundations, losses, turn):
    """Which otherwise equipped Quarters currently lack Base?

    Start from physical buildings and their actual stage, including the
    buyer in another city. Ignore the Base gate only. Keep the Specialty
    gate for Stage 4. These counts describe the investment at risk,
    irrespective of the state of research. Count each Quarter once.
    """
    from full_game_results import customer_coverage
    owners = {(k[0], k[1]):k for k,q in foundations.items()
              if q['turn'] <= turn < q.get('ended', turn+1)}
    last = defaultdict(set)
    for r in losses:
        if r['material']=='base' and r['turn']<=turn:
            last[r['key']].add((r['turn'],r['cause']))

    def classify(q,working):
        if 'BASE' in working:
            return 'working'
        if any(m[1]=='BASE' for m in q['materials']):
            return 'deposit_needs_work'
        key=owners.get((q['player'],q['plot']))
        if key is None:
            return 'unmatched_owner'
        if not last[key]:
            return 'unexplained' if foundations[key]['base'] else 'absent_at_start_and_now'
        # A recovered deposit can disappear again. Attribute the current
        # gap to the latest observation within this ownership period.
        latest=max(t for t,_ in last[key])
        reasons={cause if cause in ('harvest','DISTRICT_WONDER')
                 else 'district' if cause.startswith('DISTRICT_') else 'other_loss'
                 for t,cause in last[key] if t==latest}
        return next(iter(reasons)) if len(reasons)==1 else 'multiple_causes'

    counts=defaultdict(Counter)
    for q in quarters:
        if q['player'] not in seats or not q['ready']:
            continue
        working={m[1] for m in q['materials'] if m[3]=='true'}
        stages={p[0] for p in q['producers'] if p[2]=='2'}
        buyers={host for _,stage,host,ready,status in customer_coverage(q)['confirmed']
                if ready=='true' and status=='2' and stage in stages
                and (stage!='4' or 'SPEC' in working)}
        group=counts[classify(q,working)]
        group['quarters']+=1
        group['equipped']+=bool(buyers)
        group['equipped_outside_center']+=bool(buyers-{'DISTRICT_CITY_CENTER'})
    return dict(counts)


def summarize(arm):
    from ai_lite_harvest_records import additional_clears
    from full_game_results import quarter_rows
    end = load(arm/'protocol.json')['turn']
    source = load(arm/'source.json')
    seats = set(source['original_ai'])
    with (arm/'Lua.log').open(encoding='utf-8-sig', errors='replace') as lines:
        foundations, losses, episodes = events(lines, seats)
    return dict(
        cohorts={m: {str(d or 'all'): window(foundations, losses, m, end, d)
                     for d in (100, None)} for m in ('base', 'specialty')},
        by_industry=industry_outcomes(foundations, losses, episodes, end) if end==250 else {},
        first_owner_deposit_events=losses,
        additional_clears=additional_clears(arm/'builder-competition.csv.gz',source['map_signature'][0],losses)
                          if source.get('map_signature') else None,
        base_exposure=base_exposure(episodes, losses, end),
        base_bottlenecks={t:base_bottlenecks(quarter_rows(path),seats,foundations,losses,t)
                          for t in (100,150,200,250) if t<=end and
                          (path:=arm/f'full-census-{t}.json').is_file()},
        supply_service_gaps=service_gaps(episodes),
        working_interruptions=episodes)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('arm', type=Path)
    print(json.dumps(summarize(parser.parse_args().arm), indent=2))
