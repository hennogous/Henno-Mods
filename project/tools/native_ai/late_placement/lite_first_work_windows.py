"""Which native requests occurred while a first-work offer was available?

Read only closed firstwork0/960 logs. The archived Lua observer's one-argument
progress fallback can miss a paused project. Use actual queue spending before
the offer to find that case. Panel yields, city submissions and work each have
their own clock. A same-turn event sits on the boundary of the signal because
the native CSV and Lua log have no common intra-turn order.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from driver import load, read, require
from full_game_results import native_rows, segments
from lite_foundation_forecast import LABELS, report


def windows(lines, through):
    """Keep distinct lifetimes even when a city renews the same seller."""
    live = {}
    for line in lines:
        if 'CSC_TEST_FOUNDATION_BEGIN\t' in line:
            data = line.split('CSC_TEST_FOUNDATION_BEGIN\t', 1)[1].split()
            turn, player, city, seller, plot, district, rank, active = data
            if int(turn) > through:
                continue
            key = int(player), int(city)
            require(key not in live, 'Overlapping foundation offers for one city')
            live[key] = dict(player=key[0], city=key[1], start=int(turn),
                             producer=seller, plot=int(plot), district_id=int(district),
                             unlocked_at_start=bool(int(rank) & 1), active=active == 'true')
        elif 'CSC_TEST_FOUNDATION_END\t' in line:
            data = line.split('CSC_TEST_FOUNDATION_END\t', 1)[1].split()
            turn, player, city, seller, plot, district = data
            if int(turn) > through:
                continue
            row = live.pop((int(player), int(city)))
            require((row['producer'], row['plot'], row['district_id']) ==
                    (seller, int(plot), int(district)), 'Withdrawal points at a different foundation')
            yield dict(row, end=int(turn))
    for row in live.values():
        yield dict(row, end=None)


def classify(offer, foundation, requests, through, replacement=None):
    # K215 can be printed after completion. Clip at the physical release or
    # the next generation even if the script has not yet retired the flag.
    start = offer['start']
    end = min(t for t in (through+1, offer['end'], foundation['released'], replacement,
                          foundation['finished']) if t is not None)
    work = foundation['first_production']
    rows = [r for r in requests if start < r[0] < end]
    return dict(offer, name=foundation['city'], kind=foundation['kind'],
                prior_work=work is not None and work < start,
                first_production=work, released=foundation['released'],
                same_district=[r for r in rows if r[1] == foundation['kind']],
                other_districts=[r for r in rows if r[1] != foundation['kind']],
                boundary=[r for r in requests if r[0] in (start, end) and r[0] <= through])


def audit(folder):
    for name in ('preferences-restored', 'session-closed'):
        require(load(folder / (name+'.json'))['verified'], 'Use completed replays only')
    through = 75
    records = report(folder)
    requests = defaultdict(list)
    for r in native_rows(segments(folder, through+1), 'AI_CityBuild.csv'):
        if len(r) > 9 and r[5] == 'SUBMITTED' and r[8].startswith('DISTRICT_'):
            requests[int(r[1]), r[2]].append((int(r[0]), r[8], r[9]))
    for offer in windows(read(folder/'Lua.log').splitlines(), through):
        matches = [f for f in records['foundations'] if any(
            all(o[k] == offer[k] for k in ('player', 'city', 'plot', 'district_id', 'producer'))
            and o['turn'] == offer['start'] for o in f['offers'])]
        require(len(matches) == 1, 'Expected one original foundation for offer')
        f = matches[0]
        following = [r['start'] for r in records['foundations'] if r['start'] > f['start']
                     and all(r[k] == f[k] for k in ('player', 'city', 'kind'))]
        yield classify(offer, f, requests[f['player'], f['city']], through,
                       min(following, default=None))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed_folder', type=Path)
    root = parser.parse_args().seed_folder
    print(json.dumps({tag: list(audit(root/f'lite-workshop-{tag}-t75'))
                      for tag in LABELS}, indent=2))
