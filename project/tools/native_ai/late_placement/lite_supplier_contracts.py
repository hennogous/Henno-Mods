"""Find the last opportunity to defend a Base before a district request.

Offline only. A review is an opportunity to inspect the site. Specific
guard traces can record a new binding, a check or a failed search. Silence
cannot tell us whether an earlier rule was still active on the plot.
"""
import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from driver import load
from lite_customer_investment_results import district_contracts, winning_request
from lite_investment_results import district_starts
from lite_supply_history import events


def prospective(lines, seats):
    """Find losses of the sole proposed Base before the Quarter exists.

    An exchange names a preferred supplier even when it has backups.
    Require the same review's single-deposit trace as well. A later plan
    or an occupied Quarter site retires the earlier proposal immediately.
    Count a neighbor's action too. Follow the selling city to see what it
    actually built next. The 12-turn lifetime is an observation bound.
    """
    kinds, proposed, live = {}, {}, {}
    losses, found = [], defaultdict(list)
    for pos,line in enumerate(lines):
        prefix,*a=line.strip().split('\t')
        tag=prefix.rsplit(': ',1)[-1]
        if tag=='CSC_QUARTER_WATCH_DISTRICT_INDEX':
            info=dict(f.split('=',1) for f in a)
            kinds[int(info['index'])]=info['districtType']
        elif tag=='CSC_LIGHT_PLAN_SUPPLY':
            t,p,c,kind,site,base,_=a
            proposed[int(p),int(c),kind]=(int(t),int(site),int(base))
        elif tag=='CSC_LITE_EXCHANGE_END':
            live.pop((int(a[1]),int(a[2])),None)
        elif tag=='CSC_LITE_EXCHANGE':
            t,p,c,_,seller,q,site,_,_,base=map(int,a[:10])
            live.pop((p,c),None)
            if p not in seats or a[-1] not in ('quarter','layout') or base<0:
                continue
            kind=kinds[q]
            if proposed.get((p,seller,kind))==(t,site,base):
                live[p,c]=dict(player=p,city=seller,industry=kind,review=t,site=site,
                               supplier=base,step=a[-1])
        elif tag in ('CSC_QUARTER_WATCH_SITE','CSC_QUARTER_WATCH_OTHER_DISTRICT',
                     'CSC_QUARTER_WATCH_HARVEST'):
            r=dict(f.split('=',1) for f in a if '=' in f)
            harvest=tag=='CSC_QUARTER_WATCH_HARVEST'
            if not harvest and r['event']!='foundation':
                continue
            p,t,plot=(int(r[k]) for k in ('player','turn','plot'))
            kind='harvest' if harvest else kinds[int(r['district'])]
            if tag=='CSC_QUARTER_WATCH_SITE':
                found[p,int(r['city']),kind].append((pos,t,plot))
            for key,plan in list(live.items()):
                if not harvest and plot==plan['site']:
                    del live[key]
                elif p==plan['player'] and plot==plan['supplier']:
                    if 0<=t-plan['review']<=12:
                        losses.append((pos,dict(plan,loss=t,cause=kind)))
                    del live[key]
    for pos,loss in losses:
        starts=found[loss['player'],loss['city'],loss['industry']]
        later=next(((t,i) for stamp,t,i in starts if stamp>pos),None)
        yield dict(loss,later=later,same_plot=bool(later and later[1]==loss['site']))


def district_losses(quarters, losses):
    """Same first-loss cohort as the retention report, even for shared plots."""
    first = {}
    for row in sorted(losses, key=lambda x: x['turn']):
        key = row['key']
        if row['material'] != 'base' or not quarters[key]['base']:
            continue
        if first.setdefault(key, row['turn']) != row['turn']:
            continue
        if row['cause'].startswith('DISTRICT_') and row['cause'] != 'DISTRICT_WONDER':
            yield row


def unsupplied(folder):
    """Join the survey to the contract that actually placed a Quarter.

    An offer on the request turn has uncertain ordering. Report it
    separately from an earlier review. A founded Quarter can match the
    proposal while losing its only supplier in the intervening turns.
    """
    surveys={}
    districts,founders=district_starts(folder,surveys=surveys)
    seats=set(load(folder/'source.json')['original_ai'])
    _,submitted,selected=district_contracts(folder)
    names=defaultdict(set)
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            if 'CSC_VOCAB_SITE\t' in line or 'CSC_READY_YIELD\t' in line:
                _,t,p,c,name,*rest=line.rstrip().split('\t')
                if name.startswith('LOC_'):
                    names[int(p),int(c)].add(name)
    aliases=Counter((p,n) for (p,c),items in names.items() for n in items)
    starts=Counter((r['city'][0],r['industry'],r['founded']) for r in founders.values())
    for record in founders.values():
        p,c=record['city']
        if p not in seats or record['base']:
            continue
        industry,turn=record['industry'],record['founded']
        possible={n for pid,n,q,t in selected if (pid,q,t)==(p,industry,turn)}
        known={n for n in names[p,c] if aliases[p,n]==1}
        name=None
        if len(known)==1 and len(names[p,c])==1:
            name=next(iter(known))
        elif len(possible)==1 and starts[p,industry,turn]==1:
            name=next(iter(possible))
        contract,bid=winning_request(p,name,industry,turn,submitted,selected)
        history=surveys.get((p,c,industry),{})
        review=max((t for t in history if bid and t<=bid),default=None)
        prior=max((t for t in history if bid and t<bid),default=None)
        settled=min((t for t,plot,kind in districts[p,c] if kind=='DISTRICT_CITY_CENTER'),default=None)
        screen,target=history.get(review,('no_review' if bid else 'unknown',None))
        # A location can win with the wrong industry. Look for actual
        # supply plans in the winning request's window. A later review
        # that withdrew a target supersedes any earlier suggestion.
        other_plans=[]
        if bid:
            for (owner,city,other),timeline in sorted(surveys.items()):
                if (owner,city)!=(p,c) or other==industry:
                    continue
                stamp=max((t for t in timeline if bid-12<t<=bid),default=None)
                if stamp is None:
                    continue
                _,site=timeline[stamp]
                if site is not None:
                    other_plans.append(dict(industry=other,turn=stamp,plot=site,same_tile=site==record['plot']))
        yield dict(player=p,city=c,name=name,industry=industry,founded=turn,plot=record['plot'],settled=settled,
                   contract=contract,bid=bid,review=review,same_turn=bool(bid and bid==review),
                   screen=screen,proposed=target,prior=prior,prior_screen=history.get(prior,(None,None))[0],
                   other_plans=other_plans)


def trace(folder):
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        quarters, losses, _ = events(stream, set(load(folder/'source.json')['original_ai']))
    starts, _ = district_starts(folder)
    _, submitted, selected = district_contracts(folder)
    names, reviews, guards = defaultdict(set), defaultdict(list), defaultdict(list)
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if not any(k in line for k in ('CSC_LOCAL_CUE_REVIEW', 'CSC_VOCAB_SITE',
                                            'CSC_READY_YIELD', 'GUARD', 'CSC_LITE_LAST_BASE')):
                continue
            prefix, *a = line.rstrip().split('\t')
            tag = prefix.split(': ')[-1]
            if tag in ('CSC_VOCAB_SITE', 'CSC_READY_YIELD') and a[3].startswith('LOC_'):
                names[int(a[1]), int(a[2])].add(a[3])
            elif tag == 'CSC_LOCAL_CUE_REVIEW':
                reviews[int(a[1]), int(a[2])].append(int(a[0]))
            elif (tag.startswith('CSC_LITE_') and len(a) >= 4 and
                  ('GUARD' in tag or tag == 'CSC_LITE_LAST_BASE') and a[3].startswith('DISTRICT_')):
                guards[int(a[1]), int(a[2])].append((int(a[0]), a[3], tag[9:], *a[4:]))

    owners = Counter((p, n) for (p, _), aliases in names.items() for n in aliases)
    for loss in district_losses(quarters, losses):
        p, q, _ = loss['key']
        host, tile = loss['cause'], loss['supplier']
        founded = quarters[loss['key']]['turn']
        out = dict(player=p, quarter=q, founded=founded, tile=tile, host=host, loss=loss['turn'])
        # A neighboring city can overwrite another city's supplier. The
        # district's plot and first physical appearance identify the buyer.
        matches = [(c, t) for (pid, c), rows in starts.items() if pid == p
                   for t, i, d in rows if i == tile and d == host and t in (loss['turn']-1, loss['turn'])]
        if len(matches) == 1:
            city, start = matches[0]
            aliases = names[p, city]
            name = next(iter(aliases)) if len(aliases) == 1 else None
            if owners[p, name] != 1:
                name = None
            contract, bid = winning_request(p, name, host, start, submitted, selected)
            out.update(city=city, name=name, start=start, contract=contract, bid=bid)
            if bid is not None:
                # Exclude both boundary turns because a review could run
                # before the Quarter exists or after the contract was made.
                prior = [t for t in reviews[p, city] if founded < t < bid]
                out['review'] = max(prior, default=None)
                out['same_host'] = [r for r in guards[p, city] if founded < r[0] < bid and r[1] == host]
                out['other_exact'] = [r for r in guards[p, city] if founded < r[0] < bid
                                      and r[1] != host and r[2] == 'EXACT_SUPPLIER_GUARD'
                                      and int(r[3]) == tile]
        yield out


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--unsupplied',action='store_true',help='Audit missing Base at foundation')
    group.add_argument('--prospective',action='store_true',help='Trace sole Base losses before foundation')
    options=parser.parse_args()
    if options.prospective:
        seats=set(load(options.folder/'source.json')['original_ai'])
        with (options.folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
            results=list(prospective(lines,seats))
    else:
        results=list((unsupplied if options.unsupplied else trace)(options.folder))
    print(json.dumps(results, indent=2))
