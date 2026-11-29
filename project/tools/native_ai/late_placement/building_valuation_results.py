"""Read the matched building-yield trial before choosing a qualification package."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from lightweight_results import load


def read_trial(folder):
    protocol = load(folder/'protocol.json')
    if not load(folder/'session-closed.json')['verified'] or not (folder/'measured.json').is_file():
        raise ValueError(f'Unfinished building trial at {folder}')
    starts = []
    for line in (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace'):
        if 'CSC_LITE_READY_PRODUCER\t' in line:
            turn, _, _, building = line.split('CSC_LITE_READY_PRODUCER\t', 1)[1].split()
            if building != '-':
                starts.append(int(turn))
    previews = []
    for turn in range(25, protocol['turn']+1, 25):
        for line in (folder/f'producer-yields-{turn}.txt').read_text(encoding='utf-8', errors='replace').splitlines():
            if 'CSC_READY_YIELD\t' in line:
                t,pid,cid,name,b,marked,built,potential,actual = line.split('CSC_READY_YIELD\t',1)[1].split()
                previews.append((int(t),int(pid),int(cid),name,b,marked=='true',built=='true',float(potential),float(actual)))
    return protocol, starts, previews


def production_prefix(folder, cutoff):
    # Use the physical production ledger through the last shared unflagged
    # turn. Each row identifies the city, item and actual progress. Ignore
    # file ordering among cities, which does not represent a decision.
    with (folder/'City_BuildQueue.csv').open(encoding='utf-8-sig', newline='') as stream:
        return Counter(tuple(row) for row in csv.reader(stream,skipinitialspace=True)
                       if row and row[0].isdigit() and int(row[0])<cutoff)


def assess(zero, four):
    a, starts_a, first = read_trial(zero)
    b, starts_b, second = read_trial(four)
    same = a['shared_save']==b['shared_save'] and a['gameplay_sha256']==b['gameplay_sha256']
    if not same or (a['producer_value'],b['producer_value'])!=(0,4) or a['turn']!=b['turn']:
        raise ValueError('The two arms need the same opening, gameplay and duration, with weights zero and four')
    cutoff = min(starts_a+starts_b,default=a['turn']+1)
    control = production_prefix(zero,cutoff)
    treatment = production_prefix(four,cutoff)
    matching = control==treatment and bool(control)
    positive = [r for r in second if r[-2]>0]
    # Every alive major and every mapped building is sampled. The observer
    # writes a row when the flag, preview or actual private yield is nonzero,
    # including for the original human seat while native autoplay controls it.
    ai_seats = set(load(zero/'source.json')['original_ai'])
    if ai_seats != set(load(four/'source.json')['original_ai']):
        raise ValueError('Original AI seats differ between matched building trials')
    foreign_flags = [r for r in first+second if r[1] not in ai_seats and (r[5] or r[-2] or r[-1])]
    local_value = bool(positive) and all(r[5] and not r[6] and r[-2]==4 for r in positive)
    clean = all(r[-1]==0 for r in first+second) and all(r[-2]==0 for r in first)
    # Select an input for a full-game test. Final adoption depends on the
    # sustained Service turns and timings from those independent games.
    qualify = bool(a.get('city_buildings') and b.get('city_buildings') and matching and local_value and clean
                   and not foreign_flags)
    return dict(first_flag_turn=cutoff, unflagged_queue_rows=sum(control.values()),
                matching_early_production=matching, positive_previews=positive,
                scoped_private_value=local_value, zero_realized_private_yield=all(r[-1]==0 for r in first+second),
                observations_outside_original_ai=foreign_flags,
                qualify_city_buildings=qualify)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zero',type=Path)
    parser.add_argument('four',type=Path)
    args=parser.parse_args()
    print(json.dumps(assess(args.zero,args.four),indent=2))
