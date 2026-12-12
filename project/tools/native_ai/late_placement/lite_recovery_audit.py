"""Classify interruptions in the closed T250 Lite games.

Every episode stays in the headline Service results. Here we ask whether the
first regular census during the outage still has a functioning district or
supplier. An optional Workshop log marker provides context for late damage.
A target selection can be abandoned, repeated or omitted by that logger.
It is never counted by itself as damage, a strike or a recoverable loss.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from full_game_results import quarter_rows
from large_guidance_benchmark import benchmark_results
from lite_stage3_audit import check_closed
from vocabulary_outcomes import opening_geography


# RH_m042 logs a changed target, not every decision. Use the actual game's
# topology (including the seam) rather than rectangular coordinate distance.
MARKER = re.compile(r'\[RH_N3\] TARGET T(\d+) P(\d+) -> \((\d+),(\d+)\).*?blast (\d+)')


def history(lines, geography):
    neighbors = {p['index']:set(p['neighbors']) for p in geography['plots']}
    sites, occupants, context = defaultdict(set), defaultdict(set), defaultdict(set)
    for line in lines:
        if 'CSC_QUARTER_WATCH_SITE\t' in line:
            fields = dict(x.split('=',1) for x in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split())
            owner, uid = int(fields['player']), fields['districtID']
            plot = int(fields['plot'])
            sites[owner,uid].add(plot)
            occupants[plot].add((int(fields['turn']),owner,uid))
        # The short city-only form of this message has no extent.
        # Skip it rather than assigning a guessed area.
        elif '[RH_N3] TARGET' in line and 'blast ' in line:
            match = MARKER.search(line)
            if not match:
                raise ValueError('Check Workshop log format before reusing this audit')
            turn, other, x, y, radius = map(int,match.groups())
            group = {y*geography['width']+x}
            for _ in range(radius):
                group.update(set().union(*(neighbors[spot] for spot in group)))
            for spot in group:
                context[spot,turn].add(other)
    return sites, occupants, context


def classify(episode, observations, snapshots):
    sites, occupants, context = observations
    pid, uid = episode['player'], str(episode['producer'])
    start, stop = episode['first_inactive'], episode['last_inactive']
    result = dict(episode, turns=stop-start+1, marker=False, state='unknown_site')
    plots = sites.get((pid,uid),set())
    if len(plots)!=1:
        return result
    plot = next(iter(plots))
    # A recorded Service loss can share the game turn with a Workshop
    # choice or appear at the next reading. Count the episode only once.
    marker = any(context.get((plot,t),set())-{pid} for t in (start-1,start))
    result.update(plot=plot, marker=marker)
    t = min((n for n in snapshots if start<=n<=stop),default=None)
    if t is None:
        return dict(result,state='between_censuses')
    result['census'] = t
    row = snapshots[t].get((pid,plot))
    if row is None:
        return dict(result,state='missing_from_owner')
    # Never infer the original seller's health from its replacement.
    events = [entry for entry in occupants[plot] if entry[0]<=t]
    latest = max((entry[0] for entry in events),default=None)
    if {entry[1:] for entry in events if entry[0]==latest} != {(pid,uid)}:
        return dict(result,state='identity_changed')
    if not row['complete']:
        return dict(result,state='unfinished')
    supplies = [working for _,kind,_,working in row['materials'] if kind=='BASE']
    base = 'working' if 'true' in supplies else 'inactive' if supplies else 'absent'
    return dict(result,state='healthy' if row['ready'] else 'pillaged',base=base)


def summarize(rows):
    totals = Counter()
    for r in rows:
        totals['interruptions'] += 1
        totals['inactive_turns'] += r['turns']
        totals['resumed'] += r['resumed'] is not None
        totals[r['state']] += 1
        if 'base' in r:
            totals[r['state']+'_base_'+r['base']] += 1
        if r['marker']:
            totals['near_workshop_event'] += 1
            totals['overlapping_inactive_turns'] += r['turns']
            totals['overlapping_pillage'] += r['state']=='pillaged'
            totals['overlapping_resumed'] += r['resumed'] is not None
    return totals


def audit(folder):
    check_closed(folder)
    geography = next((g for source in (folder,*folder.parents[:3])
                      if (g:=opening_geography(source))),None)
    if not geography:
        raise ValueError('Expected the saved opening map')
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        obs = history(stream,geography)
    snapshots = {t:{(q['player'],int(q['plot'])):q
                    for q in quarter_rows(folder/f'full-census-{t}.json')}
                 for t in range(25,251,25)}
    result = benchmark_results([folder])['arms'][folder.name]
    return [classify(e,obs,snapshots) for e in result['service_recovery_episodes']]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='+')
    parser.add_argument('--details',action='store_true')
    args = parser.parse_args()
    total = Counter()
    for folder in args.folders:
        rows = audit(folder)
        counts = summarize(rows)
        print(folder,json.dumps(counts,sort_keys=True))
        total.update(counts)
        if args.details:
            print(json.dumps(rows,indent=2))
    print('Pooled',json.dumps(total,sort_keys=True))
