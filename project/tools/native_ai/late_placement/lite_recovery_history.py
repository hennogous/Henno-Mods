"""Compare requested supplier prices with native strategy changes in a full game.

Lua can ask for an improvement class on consecutive turns. The native strategy
can stay inactive after a recent stop, or another industry can already be
providing the same private yield. Count one opportunity per player, turn and
yield, then inspect the Builder's reservation and supply ledger separately.
"""
import csv
import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from driver import load
from lite_customer_investment_results import strategy_lines


def audit(lines, victories, players, signals, end):
    """Reconstruct end-of-review state from a fresh start through the last turn.

    Lua messages describe requests before the shared-weight limit.
    A repair can cover a second working input without producing another
    log line. The category split therefore counts observed requests only.
    """
    demand = defaultdict(lambda: defaultdict(set))
    for line in lines:
        if 'CSC_RECOVERY_READY\t' in line:
            t, p, _, _, strategy, _, _ = line.split('CSC_RECOVERY_READY\t')[1].split()
            keys, kind = (strategy,), 'recovery'
        elif 'CSC_PREPARE_INPUT\t' in line:
            t, p, _, _, strategy, _, _ = line.split('CSC_PREPARE_INPUT\t')[1].split()
            keys, kind = (strategy,), 'preparation'
        elif 'CSC_TEST_KEEP_INPUT\t' in line:
            t, p, _, *keys = line.split('CSC_TEST_KEEP_INPUT\t')[1].split()
            kind = 'preservation'
        else:
            continue
        for key in keys:
            demand[int(t), int(p)][key].add(kind)

    transitions = defaultdict(list)
    for row in csv.reader(victories, skipinitialspace=True):
        if len(row) >= 4 and row[2].startswith('CSC_AI_RECOVER_') and row[3] in ('Following','Stopped'):
            transitions[int(row[0]), int(row[1])].append((row[2], row[3]))

    totals, uncovered, overlap = Counter(), [], []
    for p in sorted(players):
        active, stopped = set(), {}
        for t in range(1, end + 1):
            for key, action in transitions[t, p]:
                if action == 'Following':
                    active.add(key)
                else:
                    active.discard(key)
                    stopped[key] = t
            # Use the actual loaded SQL mapping. Older independent strategies
            # had a unique yield per key and need no translation.
            live = Counter(signals[k] if signals else k for k in active)
            requested = defaultdict(set)
            for key in demand[t, p]:
                requested[signals[key] if signals else key].add(key)
            for signal, keys in sorted(requested.items()):
                reasons = set().union(*(demand[t, p][k] for k in keys))
                category = next(kind for kind in ('recovery','preservation','preparation') if kind in reasons)
                totals[category] += 1
                if live[signal]:
                    totals[category + '_covered'] += 1
                else:
                    ages = [t-stopped[k] for k in sorted(keys) if k in stopped]
                    uncovered.append(dict(player=p, turn=t, signal=signal, keys=sorted(keys),
                                          turns_since_stop=ages, category=category))
            for signal, count in sorted(live.items()):
                if count > 1:
                    overlap.append(dict(player=p, turn=t, signal=signal, strategies=count))
    return dict(counts=dict(totals), uncovered=uncovered, simultaneous=overlap)


def summarize(folder):
    catalogue = folder/'signal-catalogue.json'
    signals = {r[3]: r[2] for r in load(catalogue)['recovery']} if catalogue.exists() else {}
    players = load(folder/'source.json')['original_ai']
    victories = strategy_lines(folder,'AI_Victories.csv')
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        return audit(lines, victories, players, signals, load(folder/'protocol.json')['turn'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(json.dumps(summarize(parser.parse_args().folder), indent=2))
