"""When an unfinished RHAI5 Quarter gets renewed interest, what follows?

Limit to named Workshop placements with a matching physical foundation.
The stock Production CSV identifies the city only by name. Drop ambiguous
owners and end a site's window at release, transfer or replacement.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from full_game_results import segments, native_rows
from rhai5_foundation_delays import removal_history
from vocabulary_outcomes import read as placement_results


def follow(folder):
    source=json.loads((folder/'source.json').read_text(encoding='utf-8-sig'))
    width=source['map_signature'][0]
    lines=(folder/'Lua.log').read_text(encoding='utf-8-sig',errors='replace').splitlines()
    released=removal_history(lines,set(source['original_ai']))['events']
    ends={(str(row['player']),row['district'],row['x']+width*row['y'],row['turn']-row['age']):row['turn']
          for row in released}
    histories=defaultdict(list)
    for site in placement_results(folder)['foundations']:
        histories[site['player'],site['city'],site['district']].append(site)
    interest,queries,sites=defaultdict(list),defaultdict(set),defaultdict(list)
    for line in lines:
        if 'CSC_LITE_RESUME_INTEREST\t' in line:
            t,p,c,d=line.split('CSC_LITE_RESUME_INTEREST\t',1)[1].split()
            interest[p,c,d].append(int(t))
        elif 'CSC_LIGHT_STRATEGY_QUERY\t' in line:
            t,p,d=line.split('CSC_LIGHT_STRATEGY_QUERY\t',1)[1].split()
            queries[p,d].add(int(t))
        elif 'CSC_QUARTER_WATCH_SITE\t' in line:
            row=dict(k.split('=',1) for k in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split() if '=' in k)
            sites[int(row['plot'])].append(row)
    owners,bids,production=defaultdict(set),defaultdict(set),defaultdict(set)
    for row in native_rows(segments(folder),'AI_CityBuild.csv'):
        if len(row)>5 and row[1].isdigit():
            owners[row[2]].add(row[1])
            if len(row)>9 and row[5]=='SUBMITTED':
                bids[row[1],row[2],row[8]].add(int(row[0]))
    for row in native_rows(segments(folder),'City_BuildQueue.csv'):
        if len(row)>3 and float(row[2])>0:
            production[row[1]].add((int(row[0]),row[3]))
    for (p,c,d),history in histories.items():
        for site in history:
            birth=site['turn']
            winner=site.get('rhai5_winner')
            if birth>200 or not winner or owners[winner['city_name']]!={p}:
                continue
            name,plot=winner['city_name'],site['plot']
            stop=min([251,ends.get((p,d,plot,winner['turn']),251)]
                     +[r['turn'] for r in history if r['turn']>birth]
                     +[int(r['turn']) for r in sites[plot] if int(r['turn'])>birth and
                       r['event'] in ('ownership-change','foundation')])
            def first(turns):
                return min((t for t in turns if birth<=t<stop),default=None)
            signal=first(interest[p,c,d])
            start=first(t for t,x in production[name] if x==d)
            done=first(int(r['turn']) for r in sites[plot] if r['event']=='completion'
                       and r['player']==p and r['districtID']==site['district_id'])
            if signal is None or signal>215 or any(t is not None and t<=signal for t in (start,done)):
                continue
            # A request covers the publishing turn and the following 11.
            # An earlier contract can already be in progress at publication.
            end=min(signal+12,stop)
            other={(t,x) for t,x in production[name] if signal<=t<end and x!=d}
            yield dict(city=name,player=p,district=d,plot=plot,foundation=birth,signal=signal,
                       first_production=start,completion=done,stop=stop,
                       queried=any(signal<=t<end for t in queries[p,d]),
                       prior=any(birth<=t<signal for t in bids[p,name,d]),
                       submitted=any(signal<=t<end for t in bids[p,name,d]),
                       competing_turns=len({t for t,_ in other}),
                       competing=sorted({x for _,x in other}))


def summary(rows):
    rows=list(rows)
    def within(r,field,n):
        return r[field] is not None and r[field]<r['signal']+n
    delayed=[r for r in rows if not within(r,'first_production',12)]
    return dict(renewed=len(rows),queried=sum(r['queried'] for r in rows),
                previous_submission=sum(r['prior'] for r in rows),
                submitted12=sum(r['submitted'] for r in rows),
                no_submission_by12=sum(not r['prior'] and not r['submitted'] for r in rows),
                started12=len(rows)-len(delayed),started25=sum(within(r,'first_production',25) for r in rows),
                completed35=sum(within(r,'completion',35) for r in rows),
                cut_short12=sum(r['stop']<r['signal']+12 for r in rows),
                delayed_busy10=sum(r['competing_turns']>=10 for r in delayed),
                delayed_competitors=Counter(x for r in delayed for x in r['competing']))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='+')
    parser.add_argument('--details',action='store_true')
    args=parser.parse_args()
    rows=[dict(folder=str(f),**r) for f in args.folders for r in follow(f)]
    print(json.dumps(rows if args.details else summary(rows),indent=2))
