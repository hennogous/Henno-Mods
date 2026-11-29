"""Retain native Builder decisions around an observed loss of a sole supplier."""
import re
from collections import defaultdict


def supplier_harvests(folder, ai_seats):
    """Join exact harvests to the final-deposit observation on this or the next turn."""
    harvests = {}
    losses = []
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as events:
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

    result = set()
    for pid, plot, loss in losses:
        for turn in (loss-1, loss):
            unit = harvests.get((pid, plot, turn))
            if unit is not None:
                result.add((pid, int(plot), turn, unit))
    return result


def archive(out, logs, ai_seats):
    # The observer names the acting unit and plot. A tree can be clearing a
    # resource for another improvement or a boost. Retain the trigger and
    # reservation on that player's nearby turns so either explanation can be
    # checked after the game rotates the native logs.
    units = defaultdict(set)
    for pid, _, turn, unit in supplier_harvests(out, ai_seats):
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


def archive_prior_tiles(out, tree, prior, width, ai_seats):
    """Follow control-game suppliers even if the treatment never harvests them."""
    plots = {(pid, plot) for pid, plot, _, _ in supplier_harvests(prior, ai_seats)}
    if not tree.is_file() or not plots:
        return
    # Firaxis writes the decoded improvement and the reserved coordinates on
    # separate rows for the same city/behavior tree during a turn. Keep the
    # same raw columns as the native log so the existing reservation reader
    # can consume this extract. Clear stale intent at the next turn.
    decoded = {}
    previous_turn = None
    with tree.open(encoding='utf-8-sig', errors='replace') as source, \
            (out/'previous-supplier-reservations.csv').open('w', encoding='utf-8') as dest:
        dest.write(source.readline())
        for line in source:
            if 'Decode Trigger,' not in line and 'Reserve Plot,' not in line:
                continue
            fields = line.split(',', 6)
            if len(fields) != 7 or not fields[0].strip().isdigit() or not fields[1].strip().isdigit():
                continue
            turn, player = int(fields[0]), int(fields[1])
            if turn != previous_turn:
                decoded.clear()
                previous_turn = turn
            context = (player, fields[2], fields[3])
            if fields[5].strip() == 'Decode Trigger':
                decoded[context] = line
            elif fields[5].strip() == 'Reserve Plot' and fields[4].strip() == 'SUCCESS':
                coords = re.search(r'Reserving plot (\d+) (\d+)', fields[6])
                if coords and (player, int(coords[2])*width + int(coords[1])) in plots:
                    if context in decoded:
                        dest.write(decoded[context])
                    dest.write(line)
