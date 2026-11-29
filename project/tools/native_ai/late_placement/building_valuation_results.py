"""Read the matched building-yield trial before choosing a qualification package."""
import argparse
from collections import Counter, defaultdict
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


def building_choices(folder, endpoint):
    """Which building signals overlapped a native city selection or physical production?"""
    names, windows, active = defaultdict(set), [], {}
    pending = None
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if 'CSC_VOCAB_SITE\t' in line:
                _, pid, cid, name, *_ = line.split('CSC_VOCAB_SITE\t',1)[1].split()
                names[pid,cid].add(name)
            elif 'CSC_LITE_READY_PRODUCER\t' in line:
                t, center, _, item = line.split('CSC_LITE_READY_PRODUCER\t',1)[1].split()
                last = active.pop(center,None)
                if last is not None:
                    last['end_exclusive'] = int(t)
                pending = None
                if item != '-':
                    pending = dict(start=int(t),end_exclusive=endpoint+1,center=int(center),building=item)
                    active[center] = pending
                    windows.append(pending)
            elif 'CSC_LOCAL_CUE_REVIEW\t' in line and pending is not None:
                t, pid, cid, *_ = line.split('CSC_LOCAL_CUE_REVIEW\t',1)[1].split()
                # setProducer runs inside this city's review. The next review
                # receipt identifies its owner even when the city owns many plots.
                if int(t)==pending['start']:
                    pending['identity'] = (pid,cid)
                pending = None
    decisions, owners, production = defaultdict(list), defaultdict(set), defaultdict(list)
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig', errors='replace') as stream:
        for row in csv.reader(stream,skipinitialspace=True):
            if len(row)>6 and row[0].isdigit() and row[1].isdigit():
                owners[row[2]].add(row[1])
                if row[5].startswith(('BUILDING_','UNIT_','DISTRICT_','PROJECT_')):
                    decisions[row[1],row[2]].append((int(row[0]),row[5],row[6]))
    with (folder/'City_BuildQueue.csv').open(encoding='utf-8-sig', errors='replace') as stream:
        for row in csv.reader(stream,skipinitialspace=True):
            if len(row)>=7 and row[0].isdigit():
                production[row[1],row[3]].append(int(row[0]))
    for window in windows:
        identity = window.pop('identity',None)
        if identity is None or len(names[identity])!=1:
            continue
        pid,_ = identity
        name, = names[identity]
        start, end = window['start'], window['end_exclusive']
        window['city'] = name
        window['selections'] = [r for r in decisions[pid,name] if start<=r[0]<end]
        if owners[name]=={pid}:
            window['production_turns'] = [t for t in production[name,window['building']] if start<=t<end]
    return windows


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
                choices_while_flagged={'zero':building_choices(zero,a['turn']),'four':building_choices(four,b['turn'])},
                qualify_city_buildings=qualify)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zero',type=Path)
    parser.add_argument('four',type=Path)
    args=parser.parse_args()
    print(json.dumps(assess(args.zero,args.four),indent=2))
