"""Screen how many other Builder jobs a shared Farm signal could affect.

Use the two incoming improvements tested in the replays. A physical
neighbor and active strategy identify potential exposure. Only the native
replay can establish the actual change of price and resulting choice.
"""
import csv
import gzip
import json
import re
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

from driver import load, require
from lite_customer_investment_results import strategy_lines, contract_segments
from lite_supply_history import events
from vocabulary_outcomes import opening_geography


def reservations(lines, width):
    """Only join consecutive successful decode and reserve rows of one job."""
    intent=None
    for row in csv.reader(lines,skipinitialspace=True):
        if len(row)==7 and row[3]=='Build City Improvement' and row[0].isdigit():
            if row[4:6]==['SUCCESS','Decode Trigger']:
                match=re.fullmatch(r'Improve: (IMPROVEMENT_\w+); Value: (\d+)',row[6])
                if match:
                    intent=(row[:4],match[1],int(match[2]))
                    continue
            if intent and intent[0]==row[:4] and row[4:6]==['SUCCESS','Reserve Plot']:
                xy=re.fullmatch(r'Reserving plot (\d+) (\d+)',row[6])
                if xy and int(xy[1])<width:
                    yield int(row[0]),int(row[1]),intent[1],int(xy[1])+width*int(xy[2]),intent[2]
        intent=None


def risks(folder, start_turn=1):
    seats=load(folder/'source.json')['original_ai']
    geography=opening_geography(folder)
    adj={p['index']:set(p['neighbors']) for p in geography['plots']}
    channels=load(folder/'signal-catalogue.json')['recovery']
    mapped={h for h,j,_,_ in channels if j=='IMPROVEMENT_FARM'}
    keys={k for _,j,_,k in channels if j=='IMPROVEMENT_FARM'}
    # The lean pin has separate adoption clocks, but one common price.
    # Older independent prices need an industry-specific join instead.
    require(len({s for _,j,s,_ in channels if j=='IMPROVEMENT_FARM'})==1,
            'Expected one shared Farm price')
    demand=defaultdict(set)
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            if 'CSC_TEST_KEEP_INPUT\t' in line:
                t,p,i,*k=line.split('CSC_TEST_KEEP_INPUT\t')[1].split()
                if keys.intersection(k):
                    demand[int(t),int(p)].add(int(i))
        lines.seek(0)
        quarters,_,_=events(lines,seats)
    changes=defaultdict(list)
    for r in csv.reader(strategy_lines(folder,'AI_Victories.csv'),skipinitialspace=True):
        if len(r)>=4 and r[2] in keys:
            changes[int(r[0]),int(r[1])].append((r[2],r[3]))
    following=set()
    for pid in seats:
        live=set()
        for t in range(1,load(folder/'protocol.json')['turn']+1):
            for k,change in changes[t,pid]:
                if change=='Following':
                    live.add(k)
                elif change=='Stopped':
                    live.discard(k)
            if live:
                following.add((t,pid))
    for segment,start,end in contract_segments(folder):
        if end and end<=start_turn:
            continue
        with gzip.open(segment/'builder-competition.csv.gz','rt',encoding='utf-8-sig',errors='replace') as lines:
            for t,p,j,i,v in reservations(lines,geography['width']):
                if t<max(start,start_turn) or (end and t>=end) or p not in seats:
                    continue
                if j not in ('IMPROVEMENT_GOLF_COURSE','IMPROVEMENT_SOLAR_FARM'):
                    continue
                near=any(player==p and plot in adj[i] and q['industry'] in mapped
                         and q['turn']<t<q.get('ended',float('inf'))
                         for (player,plot,_),q in quarters.items())
                yield dict(turn=t,player=p,job=j,plot=i,value=v,near=near,
                           active=(t,p) in following,shared_request=i in demand[t,p])


def summary(rows):
    result={}
    for job in sorted({r['job'] for r in rows}):
        all_jobs=[r for r in rows if r['job']==job]
        near=[r for r in all_jobs if r['near']]
        active=[r for r in near if r['active']]
        result[job]=dict(reservations=len(all_jobs),near=len(near),active=len(active),
                         plots=sorted({r['plot'] for r in active}),
                         shared_requests=sorted({r['plot'] for r in active if r['shared_request']}))
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--start',type=int,default=1)
    args=parser.parse_args()
    print(json.dumps(summary(list(risks(args.folder,args.start))),indent=2))
