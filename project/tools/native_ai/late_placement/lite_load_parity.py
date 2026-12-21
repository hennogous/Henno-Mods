"""Compare the original and revised Lite from a single pinned game opening."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from statistics import mean

from full_game_results import census, economy, summarize


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def traces(path,seats):
    """Keep actual planner output, removing only the per-turn timer."""
    planner, found = [], set()
    with (path/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_LOCAL_CUE_FAULT' in line or 'Runtime Error:' in line:
                raise ValueError(f'Check {path} for a gameplay fault')
            if 'CSC_AI_Lite: ' in line:
                event = line.split('CSC_AI_Lite: ',1)[1].strip()
                if event.startswith(('CSC_LITE_','CSC_LIGHT_','CSC_LOCAL_CUE_')) and 'MICROS' not in event:
                    planner.append(event)
            if 'CSC_QUARTER_WATCH_SITE\t' in line:
                fields = line.rstrip().split('CSC_QUARTER_WATCH_SITE\t',1)[1].split('\t')
                row = dict(f.split('=',1) for f in fields if '=' in f)
                if row.get('event')=='foundation' and int(row['player']) in seats:
                    found.add((int(row['turn']),int(row['player']),row['quarterType'],int(row['plot'])))
    if not any(row.startswith('CSC_LOCAL_CUE_REVIEW') for row in planner):
        raise ValueError(f'No planner reviews for {path}')
    return planner,found


def timings(samples,common,endpoint):
    def window(turns):
        if not turns:
            return None
        worst = max(turns,key=lambda t:(samples[t],-t))
        return dict(n=len(turns),mean=round(mean(samples[t] for t in turns),3),
                    maximum=round(samples[worst],3),worst_turn=worst)
    return dict(all_clean=window(samples),matched=window(common),
                opening=window([t for t in common if t<=50]),
                late=window([t for t in common if t>=endpoint-50]))


def links(services,valid):
    return {(t,c['player'],c['service'],c['source'],c['customer'])
            for c in services['chains'] for t in c['turns'] if t in valid}


def compare(original,revised):
    arms = (original,revised)
    a,b = [read(path/'protocol.json') for path in arms]
    if (a['mode'],b['mode'])!=('original','lite') or not a.get('opening') or any(
            a[field]!=b[field] for field in ('seed','enabled','stack','opening','turn')):
        raise ValueError('Different starting conditions')
    if read(original/'source.json')!=read(revised/'source.json'):
        raise ValueError('Different opening maps')
    seats = set(read(original/'source.json')['original_ai'])
    endpoint = a['turn']
    clocks,services,foundations,plans = [],[],[],[]
    for path in arms:
        for receipt in ('session-closed','preferences-restored','package-restored'):
            if not read(path/(receipt+'.json'))['verified']:
                raise ValueError('Missing successful closure')
        clocks.append({int(t):s for t,s in read(path/'measured.json')['clean'].items()})
        services.append(read(path/'services.json'))
        plan,found = traces(path,seats)
        plans.append(plan)
        foundations.append(found)
    common = set(clocks[0]) & set(clocks[1])
    valid = set(services[0]['observed_turns']) & set(services[1]['observed_turns'])
    if not common or not valid:
        raise ValueError('No common observations')
    effects = [links(s,valid) for s in services]
    same_census = []
    for t in range(25,endpoint+1,25):
        left,right = [census(p/f'full-census-{t}.json',t)['rows'] for p in arms]
        if sorted(left)==sorted(right):
            same_census.append(t)
    first = next((i for i,(l,r) in enumerate(zip(*plans)) if l!=r),min(map(len,plans)))
    result = dict(common_turns=len(common),service_samples=len(valid),identical_censuses=same_census,
                  shared_foundations=len(foundations[0]&foundations[1]),
                  shared_chain_turns=len(effects[0]&effects[1]),equal_planner_prefix=first,
                  first_difference=[plan[first:first+1] for plan in plans] if plans[0]!=plans[1] else None)
    for i,mode in enumerate(('original','lite')):
        path = arms[i]
        end = path/f'full-census-{endpoint}.json'
        supply = read(path/'supply.json')
        result[mode] = dict(
            seconds=timings(clocks[i],common,endpoint),
            load_seconds=read(path/'session-source-ready.json')['loading']['seconds'],
            planner_events=len(plans[i]),foundations=len(foundations[i]),
            service_turns=len(effects[i]),service_types=Counter(k[2] for k in effects[i]),
            chains=len({k[1:] for k in effects[i]}),
            supplied=supply['supplied_foundations'],last_base_losses=supply['first_losses'],
            quarters={q:{k:s[k] for k in ('complete','base','base_improved','both','customer_any_completed')}
                      for q,s in summarize(end).items()},economy=economy(end)[0])
    return result


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('original',type=Path)
    parser.add_argument('revised',type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.original,args.revised),indent=2))
