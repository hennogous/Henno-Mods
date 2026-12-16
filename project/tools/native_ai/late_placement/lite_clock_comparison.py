"""Compare matched replay intervals and check for gameplay divergence.

The timer on UI TurnBegin T ends the wait that began on T-1. Compare
the whole wait as well as that turn's two callbacks. Everything else
includes the rest of the game, mods, the machine and measurement noise.
"""
import csv
import json
import re
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from statistics import mean, median

from driver import load, read, require


def production(path):
    with path.open(encoding='utf-8-sig',errors='replace') as stream:
        # City specialization records repeat one column per registered
        # yield. Only zero-valued timing columns may be omitted. Never
        # drop a changed production order or price to make two arms agree.
        return [[v for v in row if not re.fullmatch(r'YIELD_CSC_TIMING_\w+: 0\.0',v)]
                for row in csv.reader(stream,skipinitialspace=True)]


def measurements(folder):
    report=load(folder/'planner-clock.json')
    log=read(folder/'Lua.log')
    require(not report['skipped'],'Use a measured Lua pass')
    links=Counter(re.findall(r'CSC_MILESTONE_SERVICE_LINK\t([^\r\n]+)',log))
    sensors=dict(re.findall(r'CSC_SERVICE_OBSERVER_SECONDS\s+(\d+)\s+([0-9.]+)',log))
    intervals={}
    for turn,wall in report['clean'].items():
        following=str(int(turn)+1)
        planner=report['callbacks'][following]
        observer=float(sensors[following])
        intervals[int(turn)]=dict(wall=wall,planner=planner,observer=observer,
                                  remaining=wall-planner-observer)
    return intervals,production(folder/'AI_CityBuild.csv'),links


def compare(control,trial,first=0):
    inputs=[load(p/'inputs.json') for p in (control,trial)]
    require(all(inputs[0][key]==inputs[1][key] for key in ('save','start','end','player')),
            'Different starts, players or endpoints')
    a,build,links=measurements(control)
    b,other,observed=measurements(trial)
    common=sorted(t for t in a.keys() & b.keys() if t>=first)
    require(common,'No shared popup-free intervals')
    stats={}
    for key in ('wall','planner','observer','remaining'):
        left=[a[t][key] for t in common]
        right=[b[t][key] for t in common]
        gaps=[y-x for x,y in zip(left,right)]
        stats[key]=dict(control=mean(left),trial=mean(right),change=mean(gaps),
                        median_change=median(gaps),slower=sum(g>0 for g in gaps))
    return dict(intervals=common,production_equal=build==other,rows=[len(build),len(other)],
                links_equal=links==observed,readings=[sum(links.values()),sum(observed.values())],
                seconds=stats)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    parser.add_argument('trial',type=Path)
    parser.add_argument('--first',type=int,default=0,help='First interval start to include')
    options=parser.parse_args()
    print(json.dumps(compare(options.control,options.trial,options.first),indent=2))
