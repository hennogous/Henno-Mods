"""Screen failed Lite customer patterns against later stock district orders.

One case per player, city and host. A failed search is cheap to count but can
repeat for a city which never requests that district. Check the last failure
before the winning request, and keep later offers or terrain vetoes visible.
This only measures the opportunity for a fallback. Appeal itself needs a
contemporaneous observation, since improvements and districts change it.
"""
import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from driver import load
from lite_customer_investment_results import district_contracts, winning_request


def decisions(lines, players, submitted, selected, window=12):
    names, kinds, starts = defaultdict(set), {}, {}
    misses, offers, rivals = defaultdict(list), defaultdict(list), defaultdict(list)
    for line in lines:
        if '\t' not in line:
            continue
        prefix, *a = line.strip().split('\t')
        tag = prefix.rsplit(': ',1)[-1]
        if tag in ('CSC_VOCAB_SITE','CSC_READY_YIELD') and a[3].startswith('LOC_'):
            names[int(a[1]),int(a[2])].add(a[3])
        elif tag in ('CSC_QUARTER_WATCH_DISTRICT_INDEX','CSC_QUARTER_WATCH_OTHER_DISTRICT'):
            row = dict(x.split('=',1) for x in a)
            if tag.endswith('INDEX'):
                kinds[row['index']] = row['districtType']
            elif row['event']=='foundation':
                key = int(row['player']),int(row['city']),kinds[row['district']]
                starts.setdefault(key,(int(row['turn']),int(row['plot'])))
        elif tag in ('CSC_LITE_CUSTOMER_SEARCH_MISS','CSC_LITE_CUSTOMER_INVESTMENT',
                     'CSC_LIGHT_CUSTOMER','CSC_LITE_NATURAL_RIVAL'):
            turn,p,c,kind,plot,*rest = a
            key = int(p),int(c),kind
            if key[0] not in players:
                continue
            if tag.endswith('MISS'):
                misses[key].append((int(turn),int(plot)))
            elif tag.endswith('RIVAL'):
                rivals[key].append((int(turn),int(plot),int(rest[0])))
            else:
                # Either publisher can replace a missed clue. Include an
                # offer on the same review, even if it is later superseded.
                offers[key].append((int(turn),int(plot)))

    aliases = Counter((p,n) for (p,_),items in names.items() for n in items)
    for key, history in sorted(misses.items()):
        player,city,host = key
        found, actual = starts.get(key,(None,None))
        choices = names[player,city]
        name = next(iter(choices)) if len(choices)==1 else None
        request = None
        if found and name and aliases[player,name]==1:
            _,request = winning_request(player,name,host,found,submitted,selected)
        # A same-turn proposal can follow the native decision. The 12-turn
        # screen uses Lite's demand lifetime, not a native reservation expiry.
        prior = max((x for x in history if request and x[0]<request),default=None)
        offered = max((x for x in offers[key] if request and x[0]<request),default=None)
        if found is None:
            reason = 'no_foundation'
        elif request is None:
            reason = 'unknown_request'
        elif prior is None:
            reason = 'late'
        elif offered and offered[0]>=prior[0]:
            reason = 'offer_by_request'
        elif prior[1]==actual:
            reason = 'same_plot'
        elif request-prior[0]>window:
            reason = 'older'
        elif any(prior[0]<t<request and site==prior[1] for t,site,_ in rivals[key]):
            reason = 'stronger_rival'
        else:
            reason = 'inspect'
        yield dict(player=player,city=city,name=name,host=host,misses=len(history),
                   plots=len({i for _,i in history}),last_miss=prior,offer=offered,
                   request=request,foundation=found,actual=actual,screen=reason)


def report(folder):
    _,submitted,selected = district_contracts(folder)
    seats = set(load(folder/'source.json')['original_ai'])
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        rows = list(decisions(lines,seats,submitted,selected))
    return dict(folder=str(folder),searches=sum(r['misses'] for r in rows),
                targets=sum(r['plots'] for r in rows),cases=len(rows),
                outcomes=dict(Counter(r['screen'] for r in rows)),rows=rows)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='+')
    print(json.dumps([report(f) for f in parser.parse_args().folders],indent=2))
