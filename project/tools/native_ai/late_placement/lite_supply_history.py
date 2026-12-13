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
                    missing.pop((old, material), None)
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
        losses.append(dict(key=key, material=material, turn=turn, supplier=supplier,
                           cause=cause, decision=cause == 'harvest' or cause.startswith('DISTRICT_')))
    for gap in episodes:
        pid, _, producer = gap['key']
        previous = active[gap['down']-1, gap['material']]
        stopped = previous - active[gap['down'], gap['material']]
        # A partial log can end between the supply and Service readings.
        # Missing output on that turn cannot count as a broken link.
        gap['links_interrupted'] = (sum(p == pid and d == producer for p, d, _, _ in stopped)
                                    if {gap['down']-1, gap['down']} <= readings else None)
        for k in ('lost_plots', 'returned_plots', 'states'):
            gap[k] = sorted(gap[k])
        if 'back' in gap:
            gap['delay'] = gap['back'] - gap['down']
            gap['same_plot'] = bool(set(gap['lost_plots']).intersection(gap['returned_plots']))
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
    return dict(foundations=len(eligible), exposed=len(exposed), started_without=len(eligible)-len(exposed),
                multiple=sum(v[material] > 1 for v in eligible.values()),
                ownership_ended_before_loss=len(censored - first.keys()),
                lost=len(first), lost_to_decisions=len(affected),
                physical_decisions=len({(r['turn'], r['supplier']) for r in actions}),
                by_cause=dict(Counter(r['cause'] for r in rows)),
                decision_rate=len(affected)/len(exposed) if exposed else None)


def summarize(arm):
    end = load(arm/'protocol.json')['turn']
    seats = set(load(arm/'source.json')['original_ai'])
    with (arm/'Lua.log').open(encoding='utf-8-sig', errors='replace') as lines:
        foundations, losses, episodes = events(lines, seats)
    return dict(
        cohorts={m: {str(d or 'all'): window(foundations, losses, m, end, d)
                     for d in (100, None)} for m in ('base', 'specialty')},
        first_owner_deposit_events=losses,
        working_interruptions=episodes)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('arm', type=Path)
    print(json.dumps(summarize(parser.parse_args().arm), indent=2))
