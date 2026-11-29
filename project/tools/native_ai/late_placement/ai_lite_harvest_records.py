"""Retain native Builder decisions around an observed loss of a sole supplier."""
import re
from collections import defaultdict


def archive(out, logs, ai_seats):
    # The observer names the acting unit and plot. A tree can be clearing a
    # resource for another improvement or a boost. Retain the trigger and
    # reservation on that player's nearby turns so either explanation can be
    # checked after the game rotates the native logs.
    harvests = {}
    losses = []
    with (out/'Lua.log').open(encoding='utf-8-sig', errors='replace') as events:
        for line in events:
            if 'CSC_QUARTER_WATCH_HARVEST\t' in line:
                marker = 'CSC_QUARTER_WATCH_HARVEST\t'
            elif 'CSC_QUARTER_WATCH_SUPPLIER_LOSS\t' in line:
                marker = 'CSC_QUARTER_WATCH_SUPPLIER_LOSS\t'
            else:
                continue
            fields = dict(field.split('=', 1) for field in line.split(marker, 1)[1].split())
            pid, turn = int(fields['player']), int(fields['turn'])
            if pid not in ai_seats:
                continue
            if 'unit' in fields:
                harvests[pid, fields['plot'], turn] = int(fields['unit'])
            elif fields['lastDeposit'] == 'true':
                losses.append((pid, fields['supplier'], turn))

    units = defaultdict(set)
    for pid, plot, loss in losses:
        for turn in (loss-1, loss):
            unit = harvests.get((pid, plot, turn))
            if unit is not None:
                for nearby in range(turn-3, turn+2):
                    units[nearby, pid].add(unit)
    if not units:
        return

    for name in ('AI_Behavior_Trees.csv', 'UnitOperations.log'):
        path = logs/name
        if not path.is_file():
            continue
        with path.open(encoding='utf-8-sig', errors='replace') as source, \
                (out/('supplier-'+name)).open('w', encoding='utf-8') as dest:
            dest.write(source.readline())
            for line in source:
                if name == 'AI_Behavior_Trees.csv':
                    if not any(node in line for node in ('Decode Trigger', 'Reserve Plot', 'Clear Plot')):
                        continue
                    fields = line.split(',', 2)
                    if len(fields) == 3 and fields[0].strip().isdigit() and fields[1].strip().isdigit():
                        if (int(fields[0]), int(fields[1])) in units:
                            dest.write(line)
                else:
                    fields = line.split(',', 4)
                    if len(fields) < 5 or not fields[0].strip().isdigit() or not fields[2].strip().isdigit():
                        continue
                    relevant = units.get((int(fields[0]), int(fields[2])))
                    if relevant:
                        match = re.search(r'\((\d+)\)', fields[3])
                        if match and int(match[1]) in relevant:
                            dest.write(line)
