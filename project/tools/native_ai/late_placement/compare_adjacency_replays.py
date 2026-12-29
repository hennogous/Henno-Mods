"""Compare matched December CSC runs, including the read-only full-pass audit.

Usage: python compare_adjacency_replays.py ORIGINAL_ROOT OPTIMISED_ROOT
Each root contains the five controller sessions used by core_replay_results.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from core_replay_results import ARMS, census, contrast, read_arm


def audits(text, start, end):
    results = {}
    for row in re.findall(r'CSC_ADJ_AUDIT\t([^\r\n]+)', text):
        turn, sites, rules, properties, mismatches, yields, total = row.split()
        if int(turn) in results:
            raise ValueError(f'Duplicate audit at T{turn}')
        results[int(turn)] = dict(sites=int(sites), rules=int(rules), reads=int(properties),
                                  stale=int(mismatches), yield_reads=int(yields), yield_sum=float(total))
    if sorted(results) != list(range(start + 5, end + 1, 5)):
        raise ValueError(f'Incomplete audit at {sorted(results)}')
    return results


def observations(text):
    # Preserve duplicate links. Subject enumeration can change order on load.
    markers = ('CSC_MILESTONE_SERVICE_LINK', 'CSC_MILESTONE_SERVICE_END', 'CSC_QUARTER_WATCH_')
    return Counter(body for line in text.splitlines()
                   if (body := line.partition(': ')[2]).startswith(markers))


def compare(original, candidate, name):
    before, after = read_arm(original / name), read_arm(candidate / name)
    if before['protocol'] != after['protocol']:
        raise ValueError(f'Protocol mismatch in {name}')
    matched = contrast(before, after)
    start, end = (after['protocol'][k] for k in ('start', 'end'))
    old, new = [(root / name / 'Lua.log').read_text(encoding='utf-8-sig', errors='replace')
                for root in (original, candidate)]
    checks = audits(new, start, end)
    old_events, new_events = observations(old), observations(new)
    rich = after['protocol']['rich']
    if rich and sum(v for k, v in old_events.items() if k.startswith('CSC_MILESTONE_SERVICE_END')) != end-start:
        raise ValueError(f'Incomplete original observer history in {name}')
    mid = start + 5
    identical_mid = census(old, mid) == census(new, mid) if rich else None
    adjacency = [arm['timers']['per_turn']['adjacency'] for arm in (before, after)]
    turns = matched['turns']
    if not any(t % 5 == 4 for t in turns) or not any(t % 5 != 4 for t in turns):
        raise ValueError('Missing handoff or uninterrupted interval')
    exact = (matched['full_log_equal'] and identical_mid is not False and old_events == new_events
             and all(r['reads'] and r['sites'] and r['rules'] and not r['stale'] for r in checks.values()))
    return dict(parity=exact, times=matched, audits=checks, t225_equal=identical_mid,
                t230_rows=after['rows'], lost_observations=sum((old_events-new_events).values()),
                added_observations=sum((new_events-old_events).values()),
                service_links=sum(v for k, v in new_events.items() if k.startswith('CSC_MILESTONE_SERVICE_LINK')),
                adjacency=adjacency, adjacency_reduction=1-adjacency[1]/adjacency[0],
                load=[before['load_seconds'], after['load_seconds']])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    arms = {name: compare(args.original, args.candidate, name) for name in ARMS}
    print(json.dumps(arms, indent=2))
    if not all(row['parity'] for row in arms.values()):
        raise SystemExit('Investigate differences before claiming parity.')


if __name__ == '__main__':
    main()
