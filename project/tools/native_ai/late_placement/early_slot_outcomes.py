"""Join pre-growth plot readbacks to Civ's district submissions and foundations."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

from full_game_results import quarter_rows
from vocabulary_outcomes import read as quarter_sites


def values(fields):
    return [None if v == '-' else float(v) for v in fields]


def summarize(folder, end):
    seats = set(json.loads((folder/'source.json').read_text())['original_ai'])
    events = Counter()
    requests = Counter()
    contacts = Counter()
    links, observed = set(), set()
    readbacks = []
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            name, sep, payload = line.rstrip().partition('\t')
            if not sep:
                continue
            marker = name.rsplit(' ', 1)[-1]
            data = payload.split('\t')
            if not data[0].isdigit() or not 2 <= int(data[0]) <= end:
                continue
            t = int(data[0])
            if marker == 'CSC_MILESTONE_SERVICE_END' and data[-1]=='0':
                observed.add(t)
            elif len(data)<2 or not data[1].isdigit() or int(data[1]) not in seats:
                continue
            elif marker=='CSC_MILESTONE_SERVICE_LINK':
                links.add((t,*data[1:]))
            elif marker=='CSC_LITE_REVIEW_DUE':
                requests[data[-1]] += 1
            elif marker=='CSC_LOCAL_CUE_REVIEW':
                events['city_reviews'] += 1
            elif marker=='CSC_LITE_SLOT_CUSTOMERS':
                events['full_growing_city_reviews_one_citizen_early'] += 1
                for key,v in zip(('mapped','currently_buildable','prospective','safe_prospective_clue'),data[8:]):
                    contacts[key] += int(int(v)>0)
            elif marker in ('CSC_LITE_EARLY_YIELD','CSC_LITE_EARLY_QUARTER'):
                # No site value is invented when Civ could not price the rival.
                t,pid,cid,city,pop,district,plot,before,after,other,oa,ob = data
                readbacks.append(dict(turn=int(t),pid=int(pid),city=city,cid=cid,pop=int(pop),
                    district=district,plot=int(plot),native=values([before,after]),
                    other=None if other in ('-','-1') else int(other),other_native=values([oa,ob])))
    bids = defaultdict(list)
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig', errors='replace') as stream:
        for row in csv.reader(stream, skipinitialspace=True):
            if len(row)<10 or row[5]!='SUBMITTED' or not row[0].isdigit() or int(row[0])>end:
                continue
            if row[8].startswith('DISTRICT_') and int(row[1]) in seats:
                bids[int(row[1]), row[2], row[8]].append((int(row[0]),row[9]))
    sites = quarter_sites(folder)
    foundations = [v for v in sites['foundations'] if v['turn']<=end]
    customer_dates=defaultdict(list)
    for path in folder.glob('full-census-*.json'):
        turn=int(path.stem.rsplit('-',1)[1])
        if turn>end:
            continue
        for q in quarter_rows(path):
            for plot,host,complete,_ in q['customer_hosts']:
                customer_dates[q['player'],host,int(plot)].append((turn,complete=='true',q['plot']))
    for r in readbacks:
        key=r['pid'],r['city'],r['district']
        # Same-turn submissions have no cross-log ordering. Show the first
        # submission and the next strictly later one separately. These fields
        # describe timing; a later city review can still supersede the hint.
        rows=bids[key]
        r['first_submission']=min(rows, default=None)
        r['next_later_submission']=min((b for b in rows if b[0]>r['turn']),default=None)
        if 'QUARTER' in r['district']:
            r['next_foundation']=next(((f['turn'],f['plot']) for f in foundations if
                f['turn']>=r['turn'] and int(f['player'])==r['pid'] and f['city']==r['cid']
                and f['district']==r['district']),None)
        else:
            encounters=customer_dates[r['pid'],r['district'],r['plot']]
            r['first_mapped_customer_observation']=min((e for e in encounters if e[0]>=r['turn']),default=None)
    by_service=Counter(entry[4] for entry in links if entry[0] in observed)
    return dict(service_samples=len(observed),services=by_service,review_counts=events,wake_requests=requests,
                pre_growth_reviews_by_customer_opportunity=contacts,readbacks=readbacks,
                foundations=len(foundations),supplied_foundations=sum(f['base']>0 for f in foundations))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--end',type=int,default=100)
    args=parser.parse_args()
    print(json.dumps(summarize(args.folder,args.end),indent=2))
