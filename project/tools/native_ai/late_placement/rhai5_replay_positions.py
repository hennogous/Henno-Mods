"""Find physical opportunities for short replays without inspecting their future outcomes."""
import argparse
from collections import Counter
from pathlib import Path

from driver import load, require, sha, write_json
from full_game_results import quarter_rows


def opportunities(folder):
    """Count Quarter snapshots separately from distinct sites and Service turns."""
    protocol=load(folder/'protocol.json')
    seats=set(load(folder/'source.json')['original_ai'])
    queries=set()
    # A true query is a planner condition read. Several cities can be
    # responsible for that read. It identifies possible contamination
    # of a renewed type preference in the unchanged comparison arm.
    for file in (folder/'previous-Lua.log',folder/'Lua.log'):
        if not file.exists():
            continue
        with file.open(encoding='utf-8-sig',errors='replace') as source:
            for line in source:
                if 'CSC_LIGHT_STRATEGY_QUERY\t' in line:
                    stamp,pid,item=line.split('CSC_LIGHT_STRATEGY_QUERY\t')[1].split()
                    queries.add((int(stamp),int(pid),item))
    windows=[]
    coverage=Counter()
    for turn in range(25,protocol['turn']+1,25):
        sample=folder/f'full-census-{turn}.json'
        if not sample.exists():
            continue
        receipt=folder/'building-replay-saves'/f'receipt-{turn}.json'
        playable=False
        if receipt.exists():
            saved=load(receipt)
            playable=(saved['status']=='archived' and saved['turn']==turn and
                      saved['opening_sha256']==protocol['shared_save'] and
                      saved['native_owner']==load(folder/'session-owner.json') and
                      sha(Path(saved['archive']))==saved['sha256'])
        positions=[]
        for q in quarter_rows(sample):
            if q['player'] not in seats:
                continue
            base=[m for m in q['materials'] if m[1]=='BASE']
            if not base:
                continue
            name='DISTRICT_CSC_'+q['profile']+'_QUARTER'
            recent=any((stamp,q['player'],name) in queries for stamp in range(turn-3,turn+1))
            if not q['complete']:
                coverage['unfinished_with_base']+=1
                coverage['recent_positive_query']+=int(recent)
            if not any(m[3]=='true' for m in base):
                continue
            # Require independent host completion and damage observations.
            # A census can identify the layout. The replay checks whether
            # the city may actually select each building or resume the site.
            hosts={plot for plot,_,complete,damaged in q['customer_hosts']
                   if complete=='true' and damaged=='false'}
            buyers=[r for r in q['customers'] if r[0] in hosts and r[1] in ('2','3')]
            if not buyers:
                continue
            if not q['complete']:
                role='resume'
            elif q['ready'] and not any(stage=='2' for stage,_,_ in q['producers']) and any(
                    stage=='2' and status=='0' for _,stage,_,_,status in buyers):
                role='start'
            else:
                continue
            coverage[role]+=1
            positions.append(dict(role=role, player=q['player'],city=q['city'],quarter=q['profile'],
                                  plot=q['plot'],hosts=sorted({r[2] for r in buyers}),recent_query=recent))
        if playable:
            windows.append(dict(turn=turn,receipt=str(receipt),positions=positions))
    return dict(seed=protocol['seed'],opening=protocol['shared_save'],counts=dict(coverage),windows=windows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arm',type=Path)
    args=parser.parse_args()
    require(load(args.arm/'session-closed.json')['verified'],'Wait for the reference game to close')
    report=opportunities(args.arm)
    write_json(args.arm/'replay-positions.json',report)
    print(report['counts'])
    for window in report['windows']:
        print(window['turn'],[(p['role'],p['quarter'],p['plot'],p['recent_query']) for p in window['positions']])
