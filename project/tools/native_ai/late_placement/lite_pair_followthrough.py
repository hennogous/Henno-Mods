"""Find where a two-site layout stalls after its Quarter gets the first slot.

The physical recipient can belong to a neighboring city. In its absence,
look for a request from the original planning city and keep prior districts
separate. This is a retrospective screen for short replays, not a legality
test for the site or a measure of how long a private yield stayed active.
"""
import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from lite_customer_investment_results import district_contracts, district_strategy_history, winning_request
from lite_exchange_results import read as exchanges
from vocabulary_outcomes import opening_geography


def follow(lines, plans, neighbors, contracts, strategies=None):
    orders, submitted, selected = contracts
    names, kinds, events = defaultdict(set), {}, []
    supply, sales = defaultdict(set), defaultdict(set)
    prices, forecasts, resolved = defaultdict(list), set(), set()
    confident, focused = set(), set()
    # Match the raw line positions used in lite_exchange_results. Within a
    # turn a plan can be replaced before the second district goes down.
    for pos,line in enumerate(lines):
        prefix,*a = line.strip().split('\t')
        tag = prefix.rsplit(': ',1)[-1]
        if tag in ('CSC_VOCAB_SITE','CSC_READY_YIELD') and a[3].startswith('LOC_'):
            names[int(a[1]),int(a[2])].add(a[3])
        elif tag in ('CSC_QUARTER_WATCH_DISTRICT_INDEX','CSC_QUARTER_WATCH_OTHER_DISTRICT',
                     'CSC_QUARTER_WATCH_SITE','CSC_QUARTER_WATCH_SUPPLIER_ONLINE'):
            r = dict(f.split('=',1) for f in a)
            if tag.endswith('INDEX'):
                kinds[r['index']] = r['districtType']
                continue
            p,handle,t = (int(r[k]) for k in ('player','districtID','turn'))
            if tag.endswith('ONLINE'):
                if r['class']=='base':
                    supply[p,handle].add((pos,t))
                continue
            if int(r.get('baseWorking',0)):
                supply[p,handle].add((pos,t))
            events.append(dict(pos=pos,turn=t,player=p,city=int(r['city']),host=kinds[r['district']],
                               plot=int(r['plot']),handle=handle,event=r['event']))
        elif tag=='CSC_LITE_CUSTOMER_INVESTMENT':
            t,p,c,h,i,admission,basis = a
            prices[int(p),int(c),h].append((pos,int(t),int(i),admission,basis))
        elif tag=='CSC_LITE_SITE_PRICE' and a[-1]=='true':
            t,p,c,h,i = a[:5]
            confident.add((int(t),int(p),int(c),h,int(i)))
        elif tag=='CSC_LITE_EXCHANGE' and a[-1]=='customer' and a[7] in kinds:
            focused.add((int(a[0]),int(a[1]),int(a[2]),kinds[a[7]],int(a[8]),int(a[6])))
        elif tag=='CSC_LITE_FUTURE_BUYER':
            t,p,c,plot = map(int,a[:4])
            forecasts.add((t,p,c,plot))
        elif tag=='CSC_MILESTONE_SERVICE_END':
            t,_,unknown = map(int,a)
            if not unknown:
                resolved.add(t)
        elif tag=='CSC_MILESTONE_SERVICE_LINK':
            t,p,_,_,service,seller,buyer = a
            sales[int(p),int(seller)].add((pos,int(t),int(buyer),service))

    aliases = Counter((p,n) for (p,_),items in names.items() for n in items)
    for plan in plans:
        if plan['step']!='layout' or plan['outcome']!='exact_quarter':
            continue
        p,c,h,q = (plan[key] for key in ('player','city','host','source'))
        first = plan['decision']
        start,handle = first['turn'],first['handle']
        stop = next((e for e in events if e['pos']>first['pos'] and e['plot']==q
                     and (e['player'],e['handle'])!=(p,handle)),None)
        end = stop['pos'] if stop else float('inf')
        until = stop['turn'] if stop else float('inf')
        owned = [e for e in events if e['player']==p and e['pos']<end and e['event']=='foundation']
        later = [e for e in owned if first['pos']<e['pos']]
        adjacent = [e for e in later if e['host']==h and e['plot'] in neighbors[q]]
        local = [e for e in owned if e['city']==c and e['host']==h]
        name = next(iter(names[p,c])) if len(names[p,c])==1 else None
        if aliases[p,name]!=1:
            name=None
        requested = [t for t,kind,_,task in orders.get((p,name),())
                     if start<=t<until and kind==h and task=='Build City District']
        if adjacent:
            result = 'adjacent'
        elif local:
            result = 'already_elsewhere' if local[0]['pos']<first['pos'] else 'elsewhere'
        elif not name:
            result = 'unknown_city'
        else:
            result = 'unbuilt_request' if requested else 'no_new_local_request'
        winner = (winning_request(p,name,h,local[0]['turn'],submitted,selected)[1]
                  if name and local else None)
        # Exclude cues on the decision turn. If a neighbor took the site,
        # stop observing the planning city when the actual foundation appears.
        limit = min(winner or min(requested,default=until),adjacent[0]['turn'] if adjacent else until)
        nearby = [(t,i,status,reason) for pos,t,i,status,reason in prices[p,c,h]
                  if first['pos']<pos<end and t<limit and i in neighbors[q]]
        ready = [(t,i) for t,i,status,reason in nearby if status=='available' and reason=='working_supply']
        exact = [(t,i) for t,i in ready if (t,p,c,h,i) in confident]
        # A player preference can come from another city. Check coverage
        # at turn end, independently of the source of the request.
        history = (strategies or {}).get((p,h),())
        covered = any(next((s for dt,s in reversed(history) if dt<=t),None)=='Following'
                      for t,_ in exact)
        clients = {e['handle'] for e in adjacent}
        active = {(t,b,s) for pos,t,b,s in sales[p,handle] if first['pos']<pos<end and t in resolved}
        yield dict(player=p,city=c,name=name,host=h,quarter=plan['quarter'],source=q,turn=start,
                   result=result,request=winner,local_requests=requested,
                   working_base=min((t for pos,t in supply[p,handle] if first['pos']<=pos<end),default=None),
                   site_reviews=len(nearby),
                   ready_offer=bool(ready),confident_ready=bool(exact),strategy_covered=covered,
                   same_source=any((t,p,c,h,i,q) in focused for t,i in ready),
                   forecast=any((t,p,c,i) in forecasts for t,i,_,_ in nearby),
                   all_sales=len(active),planned_sales=sum(b in clients for _,b,_ in active))


def cases(folder):
    neighbors = {r['index']:set(r['neighbors']) for r in opening_geography(folder)['plots']}
    spells = exchanges(folder)['spells']
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        return list(follow(lines,spells,neighbors,district_contracts(folder),district_strategy_history(folder)))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='+')
    print(json.dumps({str(f):cases(f) for f in parser.parse_args().folders},indent=2))
