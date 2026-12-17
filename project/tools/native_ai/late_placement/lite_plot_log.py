"""Short diagnostic replays only. Read Civ's own city plot analysis.

The native logger prints arrays in definition index order, not database
rowid order. Capture indices in the actual game, then join each plot to
its city pass. Keep every pass, including multiple analyses in one turn.
The benchmark never enables this option or uses these turns for timing.
"""
import csv
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from driver import load, native_inventory, require, write_json


SETTING = re.compile(rb'(?m)^([ \t]*AICityBuildPlotLog[ \t]+)(\d+)(?=[ \t]*\r?$)')
TABLES = {'DISTRICTS':'Districts','BUILDINGS':'Buildings','IMPROVEMENTS':'Improvements'}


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
    require(names and all(re.fullmatch(r'(DISTRICT|BUILDING|IMPROVEMENT)_[A-Z0-9_]+',n)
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


def probe(source, study, pin, start, end, player, label, city, items, **options):
    """Stage a single short replay. Preserve the setting across controller errors."""
    from lite_service_unlock_replay import replay
    require(0<end-start<=12 and not options.get('timed') and not native_inventory(),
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
    columns=load(out/'plot-indices.json')
    width=load(source/'source.json')['map_signature'][0]
    with (out/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace',newline='') as stream:
        records=list(extract(stream,width,player,city,columns))
    require(records,'No native plot records for this city. Inspect the archived AI log')
    write_json(out/'plot-scores.json',dict(player=player,city=city,rows=records))
    return records
