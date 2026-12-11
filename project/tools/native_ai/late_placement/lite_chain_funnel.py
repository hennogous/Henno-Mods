"""Find the missing link in each Quarter's best Stage 2, 3 or 4 exchange.

Each census contributes one observation per Quarter and stage. Repeated
25-turn observations measure how persistent a gap is. They must not be
reported as distinct chains or multiplied into an estimate of Service turns.
Use the Service observers for unlocks, actual qualification and recipients.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from driver import load
from full_game_results import customer_coverage, quarter_rows


def describe(row,stage):
    cover=customer_coverage(row)
    hosts=[h for h in cover['confirmed'] if int(h[1])==stage]
    required={'BASE','SPEC'} if stage==4 else {'BASE'}
    raw={kind for _,kind,*_ in row['materials']}
    working={kind for _,kind,_,live in row['materials'] if live=='true'}
    producer=any(int(s)==stage and state=='2' for s,_,state in row['producers'])
    connected=any(h[3]=='true' and h[4]=='2' for h in hosts)
    flags=dict(founded=True,complete=row['complete'],operating_quarter=row['ready'],
               raw=required<=raw,working=required<=working,host=bool(hosts),
               operating_host=any(h[3]=='true' for h in hosts),producer=producer,buyer=connected)
    # Show everything missing. A damaged supplier and an unfinished
    # building can co-exist. No invented priority between those facts.
    missing=[]
    if not flags['operating_quarter']:missing.append('Quarter')
    if not flags['raw']:missing.append('materials')
    elif not flags['working']:missing.append('improvement')
    if not flags['host']:missing.append('host')
    elif not flags['operating_host']:missing.append('damaged or unfinished host')
    if not producer:missing.append('producer')
    if not connected:missing.append('buyer')
    return flags,missing


def survey(arms,turns):
    counts=defaultdict(Counter)
    for arm in arms:
        seats=set(load(arm/'source.json')['original_ai'])
        for turn in turns:
            for q in quarter_rows(arm/f'full-census-{turn}.json'):
                if q['player'] not in seats:continue
                for stage in (2,3,4):
                    c=counts[q['profile'],stage]
                    flags,missing=describe(q,stage)
                    for name,v in flags.items():c[name]+=int(v)
                    if not missing:c['physical_exchange']+=1
                    if len(missing)==1:c['only_missing_'+missing[0]]+=1
    return {f'{q}-{stage}':dict(c) for (q,stage),c in sorted(counts.items())}


def supplied_stage_four_sites(arms, turns):
    """Count distinct owner/Quarter sites which reached each gate at a census."""
    counts=Counter()
    for arm in arms:
        seats=set(load(arm/'source.json')['original_ai'])
        sites=defaultdict(set)
        for turn in turns:
            for q in quarter_rows(arm/f'full-census-{turn}.json'):
                if q['player'] not in seats or not q['ready']:
                    continue
                key=(q['player'],q['plot'])
                sites['operating'].add(key)
                flags,_=describe(q,4)
                if flags['raw']:
                    sites['both_materials'].add(key)
                if flags['working']:
                    sites['both_working'].add(key)
                    for gate in ('producer','host','buyer'):
                        if flags[gate]:
                            sites['supplied_with_'+gate].add(key)
                    if flags['buyer'] and flags['producer']:
                        sites['physical_exchange'].add(key)
        counts.update({gate:len(value) for gate,value in sites.items()})
    return {gate:counts[gate] for gate in ('operating','both_materials','both_working',
            'supplied_with_producer','supplied_with_host','supplied_with_buyer','physical_exchange')}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arms',nargs='+',type=Path)
    parser.add_argument('--turns',type=int,nargs='+',default=[150,175,200,225,250])
    parser.add_argument('--stage-four-sites',action='store_true',help='Count distinct sites across these dates')
    args=parser.parse_args()
    measure=supplied_stage_four_sites if args.stage_four_sites else survey
    print(json.dumps(measure(args.arms,args.turns),indent=2))
