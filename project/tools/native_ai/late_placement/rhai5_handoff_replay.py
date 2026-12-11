"""Can Civ start a Quarter if the Workshop leaves its last slot open?

Diagnostic only. Reuse the district experiment's unmodified saved replay.
The controller supplies previously observed winners in memory. Shipping
this behavior would require a real opt-in interface before land purchases.
"""
import argparse
import csv
from pathlib import Path
import re

from driver import HERE, load, lua, read, require, write_json
from rhai5_saved_building_replay import replay
from vocabulary_outcomes import RHAI5_PLACEMENT, read as site_choices


def matching_starts(source,control,start,end):
    """Require the same positive offer and winner in the archive and the control."""
    width=load(source/'source.json')['map_signature'][0]
    # A control replay can reload between the original proposal and the
    # direct placement. Recover the earlier offer from the original run.
    offers={}
    for row in site_choices(source)['records']:
        for choice in row.get('rhai5_choices',[]):
            if choice['outcome']=='quarter_on_target' and start<=choice['turn']<=end-5:
                offers[choice['turn'],int(row['player']),row['name'],row['district'],row['plot']]=int(row['city'])
    cases=[]
    used=set()
    for line in read(control/'Lua.log').splitlines():
        if 'RH_m028:' not in line or 'K243 T' not in line:
            continue
        match=RHAI5_PLACEMENT.search(line)
        cap=re.search(r'~1ig~(\d+)/(\d+)',line)
        if not match or not cap or cap[1]!=cap[2]:
            continue
        t,p,name,kind,x,y=match.groups()
        plot=int(y)*width+int(x)
        key=int(t),int(p),name,kind,plot
        if key not in offers or (int(p),offers[key]) in used:
            continue
        used.add((int(p),offers[key]))
        cases.append(dict(start=int(t),pid=int(p),city=offers[key],name=name,kind=kind,plot=plot))
    return cases


def outcomes(folder,cases,width):
    """Keep the direct planner, ordinary orders, physical starts and finishes separate."""
    lines=read(folder/'Lua.log').splitlines()
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
        builds=[row for row in csv.reader(stream,skipinitialspace=True)
                if len(row)>6 and row[0].isdigit() and row[1].isdigit()]
    result=[]
    for r in cases:
        data=dict(r,wait=[],release=[],starts=[],orders=[],direct=[],observations=[])
        for line in lines:
            if 'RH_m028:' in line and 'CSC_HANDOFF_' in line and 'CSC_HANDOFF_INSTALLED' not in line:
                event,turn,pid,cid,kind,plot,*tail=line.split('CSC_HANDOFF_',1)[1].split()
                if (int(pid),int(cid),kind,int(plot))==(r['pid'],r['city'],r['kind'],r['plot']):
                    if event=='WAIT':
                        data['wait'].append(int(turn))
                    elif event=='END':
                        data['release'].append((int(turn),tail[0]))
            elif 'RH_m028:' in line and 'K243 T' in line:
                match=RHAI5_PLACEMENT.search(line)
                if match:
                    t,p,name,kind,x,y=match.groups()
                    if (int(p),name)==(r['pid'],r['name']) and int(t)>=r['start']:
                        data['direct'].append((int(t),kind,int(y)*width+int(x)))
            elif 'CSC_QUARTER_WATCH_SITE\t' in line:
                site=dict(v.split('=',1) for v in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split() if '=' in v)
                if (int(site['player']),int(site['city']))==(r['pid'],r['city']) and int(site['turn'])>=r['start']:
                    data['starts'].append((int(site['turn']),site['event'],site['quarterType'],int(site['plot'])))
            elif 'PlotInfo: CSC_SELLER_FOUNDATION\t' in line:
                t,p,c,_,plot,kind,done,progress,_,current,_,identity=line.split('CSC_SELLER_FOUNDATION\t',1)[1].split()
                if (int(p),int(c),kind)==(r['pid'],r['city'],r['kind']) and int(t)>=r['start']:
                    data['observations'].append((int(t),int(plot),int(identity),done,float(progress),current))
        for row in builds:
            if (int(row[1]),row[2])!=(r['pid'],r['name']) or int(row[0])<r['start']:
                continue
            if row[5].startswith(('DISTRICT_','UNIT_','BUILDING_','PROJECT_')):
                data['orders'].append((int(row[0]),row[5],row[6]))
            elif len(row)>9 and row[5]=='SUBMITTED' and row[8].startswith('DISTRICT_'):
                data['orders'].append((int(row[0]),row[8],row[9]))
        result.append(data)
    return result


def run(source,receipt,manifest,end):
    start=load(receipt)['turn']
    folder=source/f'first-building-{start}-{end}'
    control=folder/'afterCompletion'
    baseline=load(control/'result.json')['inputs']
    require(baseline['start']==start and baseline['end']==end and baseline['save']==load(receipt)['sha256']
            and baseline['script']==baseline['source_script'] and load(control/'preferences-restored.json')['verified'],
            'Expected the matching unchanged saved replay')
    cases=matching_starts(source,control,start,end)
    require(cases,'No repeatable same-site single-slot choice in this interval')
    probe='local recorded='+lua(cases)+'\n'+read(HERE/'rhai5_handoff_probe.lua')
    replay(source,receipt,manifest,end,False,first_building='afterCompletion',
           handoff=dict(probe=probe,cases=cases,save=baseline['save']))
    actual=load(folder/'nativeHandoff/result.json')['inputs']
    require({k:v for k,v in actual.items() if k!='handoff'}==baseline,'Changed inputs outside the handoff')
    width=load(source/'source.json')['map_signature'][0]
    write_json(folder/'handoff-results.json',{key:outcomes(folder/key,cases,width)
                                              for key in ('afterCompletion','nativeHandoff')})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('source','receipt','manifest'):
        parser.add_argument(key,type=Path)
    parser.add_argument('--end',type=int,required=True)
    run(**vars(parser.parse_args()))
