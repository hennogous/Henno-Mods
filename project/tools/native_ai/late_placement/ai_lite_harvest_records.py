"""Retain native Builder decisions around an observed loss of a sole supplier."""
import csv
import re
import gzip
from collections import Counter, defaultdict, deque
from contextlib import ExitStack


def clear_orders(lines, width):
    """Successful Builder clearing orders keyed by turn, owner and plot.

    The competition extract drops repeated READY decodes. Use the
    reservation for the coordinates and allow only movement, checking
    and assignment steps of that same tree until the successful clear.
    A clear can remove an improvement alone. Match the subsequent loss
    of the resource separately before attributing a supply interruption.
    """
    pending = None
    orders = defaultdict(set)
    for row in csv.reader(lines, skipinitialspace=True):
        if (len(row)!=7 or row[3]!='Build City Improvement'
                or not row[0].isdigit() or not row[1].isdigit()):
            pending = None
            continue
        if row[4:6]==['SUCCESS','Reserve Plot']:
            site = re.fullmatch(r'Reserving plot (\d+) (\d+)', row[6])
            pending = None
            if site and int(site[1])<width:
                pending = row[:4], int(site[2])*width+int(site[1])
        elif pending and row[:4]==pending[0] and row[5] in ('Check Plot','Find Available Unit','Move Unit'):
            continue
        else:
            if pending and row[:4]==pending[0] and row[4:6]==['SUCCESS','Clear Plot']:
                worker = re.fullmatch(r'Clearing with (\d+)', row[6])
                if worker:
                    orders[int(row[0]),int(row[1]),pending[1]].add((row[2],int(worker[1])))
            pending = None
    return {key:next(iter(rows)) for key,rows in orders.items() if len(rows)==1}


def additional_clears(path, width, losses):
    """Supplement missing harvest callbacks without relabeling historical totals.

    The benchmark's harvest event needs a live unit object. After a
    last-charge job it can be unavailable. Require a clear on the exact
    plot one turn before an otherwise unexplained resource disappearance.
    Older games without the archive have unknown coverage.
    """
    if not path.is_file():
        return None
    with gzip.open(path,'rt',encoding='utf-8-sig',errors='replace') as lines:
        orders=clear_orders(lines,width)
    out=[]
    for loss in losses:
        if loss['cause']!='resource_changed_or_removed':
            continue
        turn,player,plot=loss['turn']-1,loss['key'][0],loss['supplier']
        exact=orders.get((turn,player,plot))
        if exact:
            out.append(dict(turn=turn,player=player,plot=plot,system=exact[0],worker=exact[1],
                            quarter=loss['key'][1],material=loss['material'],operated=loss['operated']))
    return out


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


def harvest_jobs(tree, width, events):
    """Identify the job that cleared each physical supplier, once per harvest.

    The operation event gives player, plot, turn and Builder. The retained
    tree gives the improvement it was clearing for. Keep unmatched operations
    visible when the native log was rotated on a reload.
    """
    jobs = {key: set() for key in events}
    if jobs and tree.is_file():
        with tree.open(encoding='utf-8-sig', errors='replace') as source:
            window = deque(maxlen=3)
            for row in csv.reader(source, skipinitialspace=True):
                window.append(row)
                if len(window) < 3 or len(row) != 7 or row[4:6] != ['SUCCESS', 'Clear Plot']:
                    continue
                decoded, reserved, cleared = window
                # Another job can be active in the same city on the same
                # turn. Require the uninterrupted decode/reserve/clear group
                # and the worker which actually harvested this exact plot.
                # On an existing job Decode Trigger can still print READY
                # while the reservation and Clear Plot both report SUCCESS.
                if (len(decoded) != 7 or len(reserved) != 7 or decoded[:4] != cleared[:4]
                        or reserved[:4] != cleared[:4] or decoded[4] not in ('READY','SUCCESS')
                        or decoded[5] != 'Decode Trigger'
                        or reserved[4:6] != ['SUCCESS', 'Reserve Plot']):
                    continue
                improvement = re.fullmatch(r'Improve: (IMPROVEMENT_\w+); Value: (-?\d+)', decoded[6])
                site = re.fullmatch(r'Reserving plot (\d+) (\d+)', reserved[6])
                worker = re.fullmatch(r'Clearing with (\d+)', cleared[6])
                if not (improvement and site and worker and row[0].isdigit() and row[1].isdigit()):
                    continue
                x, y = map(int, site.groups())
                key = (int(row[1]), y*width+x, int(row[0]), int(worker[1]))
                if x < width and key in jobs:
                    jobs[key].add((row[2], row[3], improvement[1], int(improvement[2])))
    cases = []
    for (player, plot, turn, unit), matches in sorted(jobs.items()):
        case = dict(player=player, plot=plot, turn=turn, unit=unit)
        if len(matches) == 1:
            system, name, improvement, value = next(iter(matches))
            case.update(system=system, tree=name, improvement=improvement, trigger_value=value)
        cases.append(case)
    return dict(operations=len(cases), by_improvement=dict(Counter(
        case.get('improvement', 'unresolved') for case in cases)), cases=cases)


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
    archive_reservations(out/'previous-supplier-reservations.csv', tree, plots, width)


def archive_observed_materials(out, tree, width, ai_seats):
    """Keep ordinary native job rows for the materials seen beside actual Quarters."""
    from full_game_results import quarter_rows
    plots = set()
    for census in out.glob('full-census-*.json'):
        for quarter in quarter_rows(census):
            if quarter['player'] in ai_seats:
                plots.update((quarter['player'],int(material[0])) for material in quarter['materials'])
    # Read after the game closes. Include earlier reservations so a supplier
    # already working at foundation can be traced. The census gives the date
    # of the Quarter relationship; an earlier job may have had another purpose.
    archive_reservations(out/'observed-material-reservations.csv', tree, plots, width,
                         competition=(out/'builder-competition.csv.gz',ai_seats))


def archive_reservations(destination, tree, plots, width, competition=None):
    if not tree.is_file() or (not plots and not competition):
        return
    # Firaxis writes the decoded improvement and the reserved coordinates on
    # separate rows for the same city/behavior tree during a turn. Keep the
    # same raw columns as the native log so the existing reservation reader
    # can consume this extract. Clear stale intent at the next turn.
    decoded = {}
    previous_turn = None
    with ExitStack() as files:
        source = files.enter_context(tree.open(encoding='utf-8-sig', errors='replace'))
        dest = files.enter_context(destination.open('w', encoding='utf-8'))
        header = source.readline()
        dest.write(header)
        other = None
        if competition:
            other = files.enter_context(gzip.open(competition[0],'wt',encoding='utf-8'))
            other.write(header)
        # A material's missing reservation has several possible causes.
        # Keep the same players' competing improvement jobs, worker searches,
        # movement and execution so those causes can be checked after rotation.
        nodes = {'Decode Trigger','Reserve Plot','Check Plot','Find Available Unit',
                 'Move Unit','Clear Plot','Build Improvement','Build Unit'}
        for line in source:
            if ('Decode Trigger,' not in line and 'Reserve Plot,' not in line and
                    not (other and ', Build City Improvement, ' in line)):
                continue
            fields = line.split(',', 6)
            if len(fields) != 7 or not fields[0].strip().isdigit() or not fields[1].strip().isdigit():
                continue
            turn, player = int(fields[0]), int(fields[1])
            if (other and player in competition[1] and fields[3].strip()=='Build City Improvement'
                    and fields[4].strip()!='READY' and fields[5].strip() in nodes):
                other.write(line)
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
