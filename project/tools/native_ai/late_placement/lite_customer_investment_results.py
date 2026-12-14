"""Audit repeated standalone Lite customer suggestions against actual districts.

A case is a player, city and district type. Count one opportunity even if the
city changes its target or several sellers want the same district. Plot matches
are a measure of execution. A different plot can still serve another Quarter.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path


def contract_segments(folder):
    """Keep the original production history up to a saved turn's start.

    The controller joins Lua observations when it changes observer. Native
    contracts live in separate CSV files. The AI decisions on that boundary
    belong to the resumed game, including where execution diverges.
    """
    receipt = folder/'resumed.json'
    if receipt.is_file():
        recovery = json.loads(receipt.read_text(encoding='utf-8-sig'))
        prior = folder.parent/Path(recovery['prior']).name
        yield prior, 0, recovery['turn']
        yield folder, recovery['turn'], None
    else:
        yield folder, 0, None


def opportunities(folder, through=250, followup=30):
    """Retain repeat offers with working supply and at least 30 turns to act."""
    names = defaultdict(set)
    kinds, founded, done = {}, {}, {}
    plans = defaultdict(list)
    forecasts = defaultdict(set)
    hosts = defaultdict(set)
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if '\t' not in line:
                continue
            prefix, *a = line.strip().split('\t')
            tag = prefix.split(': ')[-1]
            if tag in ('CSC_VOCAB_SITE','CSC_READY_YIELD') and a[3].startswith('LOC_'):
                names[int(a[1]),int(a[2])].add(a[3])
            elif tag == 'CSC_QUARTER_WATCH_DISTRICT_INDEX':
                row = dict(x.split('=',1) for x in a)
                kinds[int(row['index'])] = row['districtType']
            elif tag == 'CSC_LITE_CUSTOMER_INVESTMENT':
                t,p,c,host,plot,availability,basis = a
                hosts[int(t),int(p),int(c),int(plot)].add(host)
                if availability=='available' and basis=='working_supply' and int(t)<=through:
                    plans[int(p),int(c),host].append((int(t),int(plot)))
            elif tag == 'CSC_LITE_FUTURE_BUYER':
                t,p,c,plot,building = a
                forecasts[int(t),int(p),int(c),int(plot)].add(building)
            elif tag == 'CSC_QUARTER_WATCH_OTHER_DISTRICT':
                row = dict(x.split('=',1) for x in a)
                key = int(row['player']),int(row['city']),kinds[int(row['district'])]
                t = int(row['turn'])
                if t>through:
                    continue
                if row['event']=='foundation':
                    founded.setdefault(key,(t,int(row['plot']),row['districtID']))
                if row['complete']=='true':
                    done.setdefault((key,row['districtID']),t)

    # The native production file supplies city names, the watcher supplies
    # city IDs. Keep uncertain joins out of the contract denominator.
    owners = Counter((p,n) for (p,_),aliases in names.items() for n in aliases)
    offers = defaultdict(list)
    for path,first_turn,limit in contract_segments(folder):
        with (path/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
            for record in csv.reader(stream):
                r = [cell.strip() for cell in record]
                if len(r)>10 and r[5]=='SUBMITTED' and r[8].startswith('DISTRICT_') and r[1].isdigit():
                    t=int(r[0])
                    if t>=first_turn and (limit is None or t<limit):
                        offers[int(r[1]),r[2]].append((t,r[8],r[9],r[10]))

    for key,events in sorted(plans.items()):
        p,c,host = key
        start,tile,district = founded.get(key,(None,None,None))
        events = sorted(set((t,i) for t,i in events if start is None or t<=start))
        if len({t for t,_ in events})<2 or events[0][0]>through-followup:
            continue
        first, last = events[0][0], events[-1][0]
        aliases = names[p,c]
        name = next(iter(aliases)) if len(aliases)==1 else None
        if owners[p,name]!=1:
            name=None
        # Allow a short tail for the next native comparison. Orders before
        # first readiness (or outside that tail) are separately inspectable.
        end = min(start or through,last+12)
        trials = [r for r in offers[p,name] if first<=r[0]<=end]
        # A city can retarget the same plot. Join an offer only to an
        # unambiguous district from that review turn. Keep later nominations
        # separate so an earlier contract cannot count as follow-through.
        buyers = [(t,i,b) for t,i in events if hosts[t,p,c,i]=={host}
                  for b in sorted(forecasts.get((t,p,c,i),()))]
        later = [r for r in trials if buyers and r[0]>=buyers[0][0] and r[1]==host]
        yield dict(player=p,city=c,name=name,host=host,first=first,last=last,
                   reviews=len(events),targets=sorted({i for _,i in events}),
                   future_buyers=buyers, submitted_from_offer=later[0][0] if later else None,
                   submitted=any(r[1]==host for r in trials) if name else None,
                   contracts=trials,foundation=start,plot=tile,
                   exact=any(tile==i for _,i in events),completion=done.get((key,district)))


def totals(rows):
    return dict(opportunities=len(rows),identified=sum(bool(r['name']) for r in rows),
                with_forecast=sum(bool(r['future_buyers']) for r in rows),
                submitted_from_offer=sum(r['submitted_from_offer'] is not None for r in rows),
                submitted=sum(r['submitted'] is True for r in rows),
                founded=sum(bool(r['foundation']) for r in rows),
                exact=sum(r['exact'] for r in rows),
                complete=sum(bool(r['completion']) for r in rows))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='+')
    parser.add_argument('--details',action='store_true')
    args=parser.parse_args()
    records=[dict(folder=str(folder),**r) for folder in args.folders for r in opportunities(folder)]
    result={'total':totals(records)}
    for host in sorted({r['host'] for r in records}):
        result[host]=totals([r for r in records if r['host']==host])
    if args.details:
        result['cases']=records
    print(json.dumps(result,indent=2))
