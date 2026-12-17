"""Screen the December sea1 logs for the first useful seller forecast.

The original games recorded the combined plan score. Only count layouts
where even the highest possible score without working supply is lower.
This identifies opportunities for a replay. Only a live city can confirm
its producer's local eligibility, slot and current choice.
"""
import csv
import json
import sys
from pathlib import Path

from driver import load
from lite_customer_investment_results import strategy_lines
from lite_investment_results import district_starts
from lite_supply_history import events


def supplied(step, score, sole_base):
    # In sea1 the best unsupported layout has +4 for Specialty, +4 for
    # Stage 2, at most six ordinary yields at four points each, and a
    # two-point continuity preference. An existing customer instead gets
    # 12 for its foundation, 24 for a ready buyer and up to 8 for stage.
    # Each can earn another eight for two additional Base deposits.
    if step not in ('quarter','layout'):
        return False
    ceiling = 34 if step=='layout' else 46
    return score > ceiling + (0 if sole_base else 8)


def windows(lines, seats, indices):
    prices, pending = {}, []
    busy, published, single = set(), set(), set()
    for line in lines:
        tag,*a=line.rstrip().split('\t')
        tag=tag.split(': ')[-1]
        if tag=='CSC_VOCAB_SITE':
            key=(*map(int,a[:3]),a[4],int(a[5]))
            prices[key]=int(a[6]),int(a[7]),a[3]
        elif tag=='CSC_LIGHT_PLAN_SUPPLY':
            key=(*map(int,a[:3]),a[3],int(a[4]))
            published.add(key)
            if int(a[5])>=0:
                single.add(key)
        elif tag=='CSC_LITE_FUTURE_BUYER' or (tag=='CSC_LITE_BUILDING_PLAN' and a[9]!='-'):
            busy.add(tuple(map(int,a[:3])))
        elif tag=='CSC_LITE_EXCHANGE':
            t,p,c,_,seller,ix,tile,host,target,_,score=map(int,a[:-1])
            if p in seats and c==seller and a[-1] in ('quarter','layout'):
                pending.append((t,p,c,ix,tile,host,target,score,a[-1]))
    for t,p,c,ix,tile,host,target,score,step in pending:
        key=t,p,c,indices[ix],tile
        if key not in published or key not in prices or (t,p,c) in busy:
            continue
        gain,margin,city=prices[key]
        if gain>=12 and margin>=6 and supplied(step,score,key in single):
            yield dict(turn=t,player=p,city=c,name=city,industry=indices[ix],plot=tile,
                       host=indices[host],target=target,step=step,price=gain,margin=margin)


def audit(folder, through=150, *, technology=None, industry=None):
    """Keep the first qualifying review per owner, city and Quarter type.

    The optional technology filter is for a known producer in a pinned
    game. It uses actual ownership rather than a score or research start.
    """
    owned={}
    if technology:
        for row in csv.reader(strategy_lines(folder,'AI_Research.csv'),skipinitialspace=True):
            if len(row)>5 and row[3]==technology and row[5]=='OWNED':
                owned.setdefault(int(row[1]),int(row[0]))
    starts,_=district_starts(folder)
    seats=set(load(folder/'source.json')['original_ai'])
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        types={}
        for line in stream:
            if 'CSC_QUARTER_WATCH_DISTRICT_INDEX\t' in line:
                fields=dict(v.split('=',1) for v in line.strip().split('\t')[1:] if '=' in v)
                types[int(fields['index'])]=fields['districtType']
        stream.seek(0)
        foundation,_,_=events(stream,seats)
        stream.seek(0)
        seen=set()
        for row in windows(stream,seats,types):
            p,c,q,t=row['player'],row['city'],row['industry'],row['turn']
            if (t>through or (p,c,q) in seen or (industry and industry!=q)
                    or (technology and t<owned.get(p,through+1))):
                continue
            seen.add((p,c,q))
            found=min(((v['turn'],tile,v) for (pid,tile,_),v in foundation.items()
                       if pid==p and v['industry']==q and v['turn']>=t
                       and (v['turn'],tile,q) in starts[p,c]),key=lambda hit:hit[0],default=None)
            yield dict(row,founded=found and found[0],actual_plot=found and found[1],
                       exact=bool(found and found[1]==row['plot']),
                       first_service=found and found[2]['first_base'])


if __name__=='__main__':
    for path in sys.argv[1:]:
        for result in audit(Path(path)):
            print(json.dumps(dict(game=path,**result)))
