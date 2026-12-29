"""Read the five December 29 CSC replays. No Civ connection or game changes.

All arms time the same named event handlers. A rich arm additionally times
the benchmark readers. Report direct reader timings as well as differences
between replays, since the latter include unrelated changes in wall time.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
from statistics import mean, median


ARMS = {
    'stockFullLog': ('stock', True, False),
    'stockClock': ('stock', False, False),
    'singleClock': ('stock', False, True),
    'liteClock': ('lite', False, False),
    'liteFullLog': ('lite', True, False),
}


def load(folder, name):
    return json.loads((folder / (name + '.json')).read_text(encoding='utf-8-sig'))


def summary(values):
    values = list(values)
    if not values:
        return {'n': 0}
    return dict(n=len(values), mean=mean(values), median=median(values), maximum=max(values))


def census(text, end):
    # One T225 periodic census in rich runs and one manual endpoint in all
    # runs. Split at the end marker to avoid comparing the wrong snapshot.
    rows = []
    for kind, body in re.findall(r'CSC_ENDPOINT_(\w+)\t([^\r\n]*)', text):
        if kind != 'END':
            rows.append(kind + '\t' + body)
            continue
        turn, size = map(int, body.split())
        if turn == end:
            if not rows or len(rows) != size:
                raise ValueError(f'Incomplete T{end} census, {len(rows)} of {size}')
            return sorted(rows)
        rows.clear()
    raise ValueError(f'No T{end} census')


def fingerprints(rows):
    # full_game_census.lua adds one derived ADJACENCY row per Quarter only
    # when the Quarter watcher installed CSC_AI_QuarterAdjacencyValue.
    # Retain both hashes and compare every common field, including duplicate
    # material rows. Never silently drop an unfamiliar or incomplete record.
    def digest(lines):
        return hashlib.sha256('\n'.join(lines).encode()).hexdigest()

    facts = [row for row in rows if not row.startswith('ADJACENCY\t')]
    quarters = Counter(tuple(row.split('\t')[1:5]) for row in facts if row.startswith('QUARTER\t'))
    extras = Counter(tuple(row.split('\t')[1:5]) for row in rows if row.startswith('ADJACENCY\t'))
    if extras and extras != quarters:
        raise ValueError('Partial optional adjacency census')
    return dict(rows=len(rows), census_sha256=digest(rows), common_rows=len(facts),
                common_sha256=digest(facts))


def parse_timers(text, start, end):
    # Dumps accumulate calls between successive handoffs. Some callbacks
    # can trigger others synchronously. Do not sum unrelated families as
    # if they were exclusive samples of CPU time.
    times = defaultdict(float)
    counts = Counter()
    maxima = defaultdict(float)
    blocks = defaultdict(dict)
    for turn, name, count, elapsed, peak in re.findall(
            r'CSC_CORE_PROFILE\s+(\d+)\s+(\S+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)', text):
        block = blocks[int(turn)]
        if name in block:
            raise ValueError(f'Duplicate timing row at T{turn} for {name}')
        block[name] = dict(calls=int(count), seconds=float(elapsed))
        counts[name] += int(count)
        times[name] += float(elapsed)
        maxima[name] = max(maxima[name], float(peak))
    if set(blocks) != set(range(start+5, end+1, 5)):
        raise ValueError(f'Unexpected timer dumps {set(blocks)}')
    families = defaultdict(float)
    for name, value in times.items():
        families[name.split('.')[0]] += value / (end-start)
    service_rows = re.findall(r'CSC_SERVICE_OBSERVER_SECONDS\s+(\d+)\s+([\d.]+)', text)
    if service_rows and [int(t) for t, _ in service_rows] != list(range(start+1, end+1)):
        raise ValueError('Missing or repeated Service timing')
    service = {int(t): float(v) for t, v in service_rows}
    # These three independent benchmark readers are timed separately from
    # the turn clock. Their cost is spread over all ten simulated turns.
    readers = sum(service.values()) + times.get('watch', 0) + times.get('census', 0)
    return dict(per_turn=dict(families), calls=counts, total_seconds=dict(times),
                max_callback=dict(maxima), service_seconds=service, blocks=dict(blocks),
                reader_seconds_per_turn=readers / (end-start))


def read_arm(folder):
    protocol = load(folder, 'protocol')
    start, end = protocol['start'], protocol['end']
    if (protocol['mode'], protocol['rich'], protocol['single']) != ARMS[folder.name]:
        raise ValueError(f'Unexpected arm {folder}')
    for name in ('preferences-restored', 'package-restored', 'session-closed',
                 'grand-eras', 'session-source-ready'):
        if not load(folder, name)['verified']:
            raise ValueError(f'Unverified {name} in {folder}')
    # One installation received a concurrent art update. Keep this visible
    # even when the endpoint records and gameplay callbacks are identical.
    restored = load(folder, 'package-restored')
    closed = load(folder, 'session-closed')
    if closed.get('manual_reconciliation') and not restored.get('reconciled'):
        raise ValueError(f'Missing restoration evidence in {folder}')
    if load(folder, 'session-load-input')['sha256'] != protocol['save']:
        raise ValueError(f'Wrong source save in {folder}')
    text = (folder / 'Lua.log').read_text(encoding='utf-8-sig', errors='replace')
    if any(s in text for s in ('Runtime Error', 'CSC_MILESTONE_SERVICE_FAULT',
                               'CSC_LOCAL_CUE_FAULT', 'CSC_QUARTER_WATCH_FAULT')):
        raise ValueError(f'Check Lua faults in {folder}')
    times = parse_timers(text, start, end)
    rows = census(text, end)
    clean = {int(t): v for t, v in load(folder, 'measured')['clean'].items()}
    if not clean or any(t <= start or t >= end or t % 5 == 0 for t in clean):
        raise ValueError('Check clean turn window')
    for observed in (times['service_seconds'], times['calls']['watch'], times['calls']['census']):
        if bool(observed) != protocol['rich']:
            raise ValueError(f'Benchmark observation mismatch in {folder}')
    counts = None
    if (folder / 'load-counts.json').exists():
        counts = load(folder, 'load-counts')
        counts.pop('city_center_ids', None)
    return dict(protocol=protocol, clean=clean, timers=times, **fingerprints(rows),
                load_counts=counts, restoration=restored,
                load_seconds=load(folder, 'session-source-ready')['loading']['seconds'])


def contrast(a, b):
    if any(a['protocol'][k] != b['protocol'][k] for k in ('mode', 'save', 'start', 'end')):
        raise ValueError('Unmatched save or turns')
    turns = sorted(a['clean'].keys() & b['clean'].keys())
    if not turns:
        raise ValueError('No common clean intervals')
    result = dict(endpoint_equal=a['common_sha256'] == b['common_sha256'],
                  full_log_equal=a['census_sha256'] == b['census_sha256'], turns=turns)
    for kind, subset in [('all', turns), ('interior', [t for t in turns if t % 5 != 4]),
                         ('return', [t for t in turns if t % 5 == 4])]:
        result[kind] = dict(left=summary(a['clean'][t] for t in subset),
                            right=summary(b['clean'][t] for t in subset),
                            delta=summary(a['clean'][t]-b['clean'][t] for t in subset))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    arms = {name: read_arm(args.root / name) for name in ARMS}
    pairs = {a + '_minus_' + b: contrast(arms[a], arms[b]) for a, b in [
        ('stockFullLog', 'stockClock'), ('liteFullLog', 'liteClock'),
        ('stockClock', 'singleClock')]}
    print(json.dumps(dict(arms=arms, comparisons=pairs), indent=2))


if __name__ == '__main__':
    main()
