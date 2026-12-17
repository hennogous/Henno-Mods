"""Short diagnostic replays only. Read Civ's own city plot analysis.

The native logger prints arrays in definition index order, not database
rowid order. Capture indices in the actual game, then join each plot to
its city pass. Keep every pass, including multiple analyses in one turn.
The benchmark never enables this option or uses these turns for timing.
"""
import csv
import re
from collections import defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from driver import load, native_inventory, require, write_json


SETTING = re.compile(rb'(?m)^([ \t]*AICityBuildPlotLog[ \t]+)(\d+)(?=[ \t]*\r?$)')
TABLES = {'DISTRICTS':'Districts','BUILDINGS':'Buildings','IMPROVEMENTS':'Improvements',
          'UNITS':'Units','PROJECTS':'Projects'}


def set_level(data, level):
    matches = list(SETTING.finditer(data))
    require(len(matches)==1, 'Expected one native plot log setting')
    start, end = matches[0].span(2)
    return data[:start]+level+data[end:], data[start:end]


def change(path, before, after):
    if after==before:
        return
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(after)
    temporary = Path(f.name)
    try:
        require(path.read_bytes()==before, 'User options changed while staging the plot log')
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def restore(path, backup):
    # Civ can write unrelated preferences at exit. Only put back the
    # original value of the switch we changed, preserving other settings.
    before = path.read_bytes()
    _, original = set_level(backup.read_bytes(), b'1')
    after, current = set_level(before, original)
    require(current in (original,b'1'), 'Native log option changed independently')
    change(path,before,after)
    require(set_level(path.read_bytes(), b'1')[1]==original, 'Native log option not restored')


def indices(controller, out, items):
    """Capture only the requested types. A missing type is a diagnostic failure."""
    names = sorted(set(items))
    require(names and all(re.fullmatch(r'(DISTRICT|BUILDING|IMPROVEMENT|UNIT|PROJECT)_[A-Z0-9_]+',n)
                          for n in names), 'Invalid diagnostic type')
    script = []
    for name in names:
        table = TABLES[name.partition('_')[0]+'S']
        script.append(f"print('CSC_PLOT_INDEX','{name}',GameInfo.{table}['{name}'].Index)")
    reply = controller.cmd('\n'.join(script),'GameCore_Tuner','native-plot-indices')
    rows = {k:int(i) for k,i in re.findall(r'CSC_PLOT_INDEX\s+([A-Z0-9_]+)\s+(\d+)',reply)}
    require(sorted(rows)==names, 'Incomplete native plot index table')
    write_json(out/'plot-indices.json',rows)


def extract(stream, width, seat, city, columns):
    """Decode the native two-decimal Q8 display. Preserve the invalid sentinel."""
    active = None
    plot = None
    serial = 0
    for row in csv.reader(stream,skipinitialspace=True):
        if len(row)<4:
            continue
        field = row[3].strip()
        if field=='PLOT ANALYSIS LOG':
            active = None
            plot = None
            if row[1].strip()==str(seat) and row[2].strip()==city:
                serial += 1
                active = (int(row[0]),serial)
        elif active and re.fullmatch(r'\d+ \d+',field):
            plot = None
            if (int(row[0]),int(row[1]))==(active[0],seat):
                x,y = map(int,field.split())
                plot = dict(turn=active[0],review=active[1],plot=x+width*y,owned=row[4].strip()=='OWNED')
        elif plot and field in TABLES:
            # Slot zero is the first numeric value after the category.
            for name,index in columns.items():
                if name.startswith(field[:-1]+'_'):
                    require(4+index<len(row), 'Truncated '+field+' array')
                    yield dict(**plot,item=name,value=float(row[4+index]))


def quote_history(lines, width, players, columns):
    """Find earlier plot analyses that could have supplied a district price.

    An ordinary request typically truncates a positive two-decimal score
    to an integer. Retain every same-city match already printed, including
    ties. An amount alone cannot identify a reservation or its start turn.
    """
    quotes = defaultdict(list)
    context = tile = None
    for row in csv.reader(lines, skipinitialspace=True):
        if len(row)<4:
            continue
        if row[3]=='PLOT ANALYSIS LOG':
            context = (int(row[0]),int(row[1]),row[2])
            tile = None
        elif context and re.fullmatch(r'\d+ \d+',row[3]):
            tile = None
            if (int(row[0]),int(row[1]))==context[:2] and context[1] in players:
                x,y = map(int,row[3].split())
                tile = x+y*width
        elif tile is not None and row[3]=='DISTRICTS':
            turn,pid,city = context
            for kind,index in columns.items():
                value = float(row[4+index])
                if value>=1:
                    quotes[pid,city,kind,int(value)].append((turn,tile,value))
        elif (len(row)>=11 and row[5]=='SUBMITTED' and row[10]=='Build City District'
              and row[8] in columns and int(row[1]) in players):
            pid,city,kind = int(row[1]),row[2],row[8]
            value = float(row[9].removeprefix('VALUE '))
            matches = quotes.get((pid,city,kind,value),()) if value>0 else ()
            yield dict(turn=int(row[0]),player=pid,city=city,contract=row[4],item=kind,
                       value=value,possible_quotes=list(matches))


def nominations(folder, width, players):
    """Use the session's actual district indices. Include every original AI."""
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        columns = {}
        for line in stream:
            if 'CSC_QUARTER_WATCH_DISTRICT_INDEX\t' in line:
                fields=dict(v.split('=',1) for v in line.strip().split('\t')[1:] if '=' in v)
                columns[fields['districtType']]=int(fields['index'])
    require(columns, 'Missing the loaded district indices')
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace',newline='') as stream:
        return list(quote_history(stream,width,players,columns))


def choice_tree(lines, player, city, start, end):
    """Keep the original reservation steps even if production submits later."""
    for row in csv.reader(lines,skipinitialspace=True):
        if (len(row)>=7 and row[0].isdigit() and start<=int(row[0])<=end
            and row[1]==str(player) and row[2]=='City '+city and row[3] in
            ('Build City District','Build Trigger District','Seek Target Wonder')):
            yield row


def probe(source, study, pin, start, end, player, label, city, items, **options):
    """Stage a single short replay. Preserve the setting across controller errors."""
    from lite_service_unlock_replay import replay
    # Allow a review interval followed by the wait from nomination to
    # foundation. The second Teotihuacan order took six further turns.
    # Wonder and customer orders can already be in progress in the save
    # immediately before submission. Allow the previous 25-turn checkpoint
    # and five turns for selection when observing placement alternatives.
    # Keep the much larger plot log off in benchmarks.
    limit = 30 if options.get('watch_wonder') or options.get('surveys') else 20
    require(0<end-start<=limit and not options.get('timed') and not native_inventory(),
            'Use an idle machine and an untimed short replay')
    require(not (study/label).exists() and not (study/'PAUSE').exists(), 'Check replay queue')
    user=Path(load(source.parent.parent/'study.json')['pins']['userdata'])
    path=user/'UserOptions.txt'
    backup=study/(label+'-original-options.txt')
    original=path.read_bytes()
    staged,_=set_level(original,b'1')
    with backup.open('xb') as f:
        f.write(original)
    change(path,original,staged)
    try:
        replay(source,study,pin,start,end,player,label,plot_items=items,**options)
    finally:
        require(not native_inventory(), 'Game still open. Restore plot option once closed')
        restore(path,backup)
    out=study/label
    # This file rotates on the next launch. Retain just this city's
    # district and Wonder tasks after settings have been restored.
    raw=user/'Logs/AI_Behavior_Trees.csv'
    if raw.is_file():
        with raw.open(encoding='utf-8-sig',errors='replace',newline='') as stream:
            write_json(out/'placement-tree.json',list(choice_tree(stream,player,city,start,end)))
    columns=load(out/'plot-indices.json')
    width=load(source/'source.json')['map_signature'][0]
    with (out/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace',newline='') as stream:
        records=list(extract(stream,width,player,city,columns))
    require(records,'No native plot records for this city. Inspect the archived AI log')
    write_json(out/'plot-scores.json',dict(player=player,city=city,rows=records))
    return records
