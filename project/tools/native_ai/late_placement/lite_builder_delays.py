"""Separate unstaffed jobs from late nominations using an existing Lite game.

Work back from each founding owner's completion. The watcher supplies live
counts, while the map tags identify which original deposits to look for in
the native Build City Improvement history. No additional polling in game.
"""
import csv
import gzip
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from driver import load, require
from lite_customer_investment_results import contract_segments, strategy_lines
from lite_investment_results import base_catalogue
from lite_supply_history import events


def reservations(lines, width):
    """Keep the first worker lookup for a specific reservation, if recorded.

    The compact archive omits idle nodes and includes other jobs in the
    same city. Never carry a lookup over a new trigger, turn or city.
    """
    pending = None
    for row in csv.reader(lines, skipinitialspace=True):
        if (len(row) != 7 or not row[0].isdigit() or not row[1].isdigit()
                or row[3] != 'Build City Improvement'):
            pending = None
            continue
        if row[4:6] == ['SUCCESS', 'Reserve Plot']:
            pending = None
            match = re.fullmatch(r'Reserving plot (\d+) (\d+)', row[6])
            if match and int(match[1]) < width:
                pending = row[:4], int(match[2])*width + int(match[1])
                yield int(row[0]), int(row[1]), pending[1], 'reserved'
        elif pending and row[:4] == pending[0] and row[5] == 'Check Plot':
            continue
        else:
            if pending and row[:4] == pending[0] and row[5] == 'Find Available Unit':
                result = {('SUCCESS','Found: UNIT_BUILDER'): 'found',
                          ('FAILURE','Seeking: UNIT_BUILDER'): 'missing'}.get((row[4],row[6]))
                if result:
                    yield int(row[0]), int(row[1]), pending[1], result
            pending = None


def first_window(start, complete, owned_until, inputs, history):
    """Count from foundation through the tenth turn after completion."""
    end = min(complete+10, owned_until-1)
    return {action: min((t for tile in inputs for t in history.get((tile, action), ())
                         if start <= t <= end), default=None)
            for action in ('reserved', 'found', 'missing')}


def audit(folder):
    folder = Path(folder)
    source = load(folder/'source.json')
    width = source['map_signature'][0]
    tags = base_catalogue([folder])
    require(tags and load(folder/'protocol.json')['turn'] == 250, 'Use a tagged T250 game')
    require(load(folder/'session-closed.json')['verified'], 'Wait for the game to close')
    jobs = defaultdict(lambda: defaultdict(list))
    for part, lo, hi in contract_segments(folder):
        with gzip.open(part/'builder-competition.csv.gz', 'rt', encoding='utf-8-sig',
                       errors='replace') as stream:
            for turn, pid, tile, action in reservations(stream, width):
                if lo <= turn and (hi is None or turn < hi):
                    jobs[pid][tile, action].append(turn)
    adoption = defaultdict(list)
    for row in csv.reader(strategy_lines(folder,'AI_Victories.csv'), skipinitialspace=True):
        if len(row) >= 4 and row[2] == 'CSC_AI_WANT_UNIT_BUILDER':
            adoption[int(row[1])].append((int(row[0]), row[3]))
    neighbors, online, reviews = defaultdict(list), defaultdict(list), defaultdict(list)
    complete = {}
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        foundations, losses, _ = events(stream, set(source['original_ai']))
        stream.seek(0)
        for line in stream:
            if 'CSC_LOCAL_CUE_REVIEW\t' in line:
                t, p, city = map(int,line.split('CSC_LOCAL_CUE_REVIEW\t')[1].split()[:3])
                reviews[p,city].append(t)
                continue
            if 'CSC_QUARTER_WATCH_' not in line:
                continue
            kind, _, fields = line.split('CSC_QUARTER_WATCH_',1)[1].partition('\t')
            if kind not in ('NEIGHBOR','SUPPLIER_ONLINE','SITE'):
                continue
            row = dict(x.split('=',1) for x in fields.strip().split('\t') if '=' in x)
            t = int(row['turn'])
            if kind == 'NEIGHBOR':
                if row['event'] == 'foundation' and int(row['district']) < 0:
                    neighbors[t,int(row['plot'])].append(row)
            elif kind == 'SITE':
                if row['complete'] == 'true':
                    complete.setdefault((int(row['player']),int(row['plot']),row['districtID']), row)
            elif row['class'] == 'base':
                online[int(row['player']),int(row['quarter']),row['districtID']].append(t)

    for key, q in foundations.items():
        p, plot, _ = key
        start, end = q['turn'], q.get('ended',251)
        if not q['base'] or start > 200 or key not in complete:
            continue
        opened = complete[key]
        t = int(opened['turn'])
        if t < start or t+10 >= end:
            continue
        working = min((u for u in online[key] if t < u < end), default=None)
        if int(opened['baseWorking']):
            status = 'ready'
        elif not int(opened['base']):
            status = 'lost'
        elif working and working <= t+10:
            status = 'within10'
        elif any(r['key']==key and r['material']=='base' and r['turn']<=t+10 for r in losses):
            status = 'lost'
        else:
            status = 'late' if working else 'unseen'
        family = q['industry'].removeprefix('DISTRICT_CSC_').removesuffix('_QUARTER')
        # Restrict the attribution to initial, owned, mapped resources.
        # A player can reserve one of these for a different improvement.
        tiles = {int(r['neighbor']):r for r in neighbors[start,plot] if int(r['owner']) == p
                 and (family,r['resource']) in tags}
        active = any(next((s for u,s in reversed(adoption[p]) if u <= turn),None)=='Following'
                     for turn in range(start,t))
        yield dict(player=p, plot=plot, family=family, foundation=start, completion=t,
                   status=status, first_service=q['first_base'], original_tiles=sorted(tiles),
                   damaged=any(r['pillaged']=='true' for r in tiles.values()),
                   review=any(start<u<t for u in reviews[p,int(opened['city'])]),
                   active=active, **first_window(start, t, end, tiles, jobs[p]))


if __name__ == '__main__':
    for game in sys.argv[1:]:
        for result in audit(game):
            print(json.dumps(dict(game=game, **result)))
