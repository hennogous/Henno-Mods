"""Check owner-local returns against the five adjacency-optimised replays."""
import argparse
import json
from pathlib import Path
import re

from compare_adjacency_replays import audits, compare
from core_replay_results import ARMS, read_arm


def payout_checks(log):
    # A handoff and a subsequent city event can share the same turn number.
    # Keep the samples separately to catch drift before the next global pass.
    checks = []
    event = None
    for kind, body in re.findall(r'CSC_RETURN_(EVENT|AUDIT)\t([^\r\n]+)', log):
        if kind == 'EVENT':
            if event:
                raise ValueError('Missing event sample')
            event = body.split()
            continue
        turn, cities, population, reads, stale, rates, stacks = map(int, body.split())
        if event and int(event[0]) != turn:
            raise ValueError('Wrong turn in event sample')
        checks.append(dict(turn=turn, source=event[1] if event else 'checkpoint',
                           cities=cities, population=population, reads=reads, stale=stale,
                           active_rates=rates, active_stacks=stacks))
        event = None
    if event or [x['turn'] for x in checks if x['source'] == 'checkpoint'] != [225, 230]:
        raise ValueError('Missing return audit')
    if [x['turn'] for x in checks if x['source'] != 'checkpoint'] != [220, 225]:
        raise ValueError('Missing local event audit')
    return checks


def result(original, candidate, name):
    row = compare(original, candidate, name)
    old, new = [(root / name / 'Lua.log').read_text(encoding='utf-8-sig', errors='replace')
                for root in (original, candidate)]
    row['adjacency_checks_equal'] = audits(old, 220, 230) == row['audits']
    row['returns_checks'] = payout_checks(new)
    row['parity'] = (row['parity'] and row['adjacency_checks_equal']
                     and all(x['cities'] and x['reads'] and not x['stale'] for x in row['returns_checks']))
    timers = [read_arm(root / name)['timers'] for root in (original, candidate)]
    row['returns'] = [t['per_turn']['returns'] for t in timers]
    row['returns_reduction'] = 1 - row['returns'][1] / row['returns'][0]
    row['returns_events'] = [{k: n for k, n in t['calls'].items() if k.startswith('returns.')}
                             for t in timers]
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    arms = {name: result(args.original, args.candidate, name) for name in ARMS}
    print(json.dumps(arms, indent=2))
    if not all(row['parity'] for row in arms.values()):
        raise SystemExit('Investigate differences before claiming parity.')
