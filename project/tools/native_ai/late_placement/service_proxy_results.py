"""Summarize matched Service turns, supply chains and observed player turn times."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from math import ceil
from pathlib import Path
from statistics import mean, median

from lightweight_results import compare, load
from vocabulary_outcomes import read as site_reviews


def timing(turns):
    ordered=sorted(seconds for _,seconds in turns)
    return dict(samples=len(ordered),mean=mean(ordered),median=median(ordered),
                p95=ordered[ceil(len(ordered)*.95)-1],maximum=ordered[-1],
                last_50_mean=mean(s for t,s in turns if t>=151))


def decisions(folder):
    seats=set(load(folder/'source.json')['original_ai'])
    contracts=defaultdict(set)
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
        for row in csv.reader(stream,skipinitialspace=True):
            if len(row)<10 or not row[1].isdigit() or int(row[1]) not in seats or row[6]!='UNIT_BUILDER':
                continue
            if row[5] in ('SUBMITTED','COMPLETED'):
                contracts[row[5]].add((row[1],row[4]))
    return {state:len(ids) for state,ids in contracts.items()}


def planned_supply(folder):
    """Count continuous plans exposing a sole deposit and its observed harvest."""
    current={}
    episodes=[]
    for line in (folder/'Lua.log').read_text(encoding='utf-8-sig',errors='replace').splitlines():
        if 'CSC_LIGHT_PLAN_SUPPLY\t' in line:
            t,p,c,q,site,base,spec=line.split('CSC_LIGHT_PLAN_SUPPLY\t',1)[1].split()
            for kind,deposit in [('base',base),('spec',spec)]:
                key=(p,c,q,kind)
                previous=current.get(key)
                if previous and previous['identity']==(site,deposit):
                    continue
                current.pop(key,None)
                if deposit!='-1':
                    row=dict(identity=(site,deposit),player=p,kind=kind,turn=int(t),harvest=False)
                    current[key]=row
                    episodes.append(row)
        elif 'CSC_FLOOR_REVIEW\t' in line:
            t,p,c,q,_,_,_,site,_=line.split('CSC_FLOOR_REVIEW\t',1)[1].split()
            if site=='-1':
                for kind in ('base','spec'):
                    current.pop((p,c,q,kind),None)
        elif 'CSC_QUARTER_WATCH_HARVEST\t' in line:
            fields=dict(s.split('=',1) for s in line.split('CSC_QUARTER_WATCH_HARVEST\t',1)[1].split())
            for row in current.values():
                if row['player']==fields['player'] and row['identity'][1]==fields['plot']:
                    row['harvest']=True
        elif 'CSC_QUARTER_WATCH_SITE\t' in line:
            fields=dict(s.split('=',1) for s in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split() if '=' in s)
            if fields['event']=='foundation':
                for kind in ('base','spec'):
                    current.pop((fields['player'],fields['city'],fields['quarterType'],kind),None)
    return {kind:dict(episodes=sum(r['kind']==kind for r in episodes),
                       harvested=sum(r['kind']==kind and r['harvest'] for r in episodes))
            for kind in ('base','spec')}


def summarize(root):
    arms=['stock-t200','proxy-t200','full-t200']
    seeds=load(root/'study.json')['seeds']
    matches={}
    totals=defaultdict(Counter)
    pooled_turns=defaultdict(list)
    pooled_counts=defaultdict(Counter)
    catalogue=None
    excluded=None
    for seed in seeds:
        folders=[root/str(seed)/a for a in arms]
        if not all((p/'measured.json').is_file() for p in folders):
            continue
        matched=compare(folders)
        native=load(folders[1]/'stock-controls.json')
        types=set(native['service_types'])
        exceptional=set(native['wonder_services'])|{'BUILDING_CSC_TAILORS_STAGE_2_SERVICE'}
        if catalogue is not None and (types!=catalogue or exceptional!=excluded):
            raise ValueError('Seeds loaded different Service catalogues')
        catalogue,excluded=types,exceptional
        clocks={p.name:{int(k):v for k,v in load(p/'measured.json')['clean'].items()} for p in folders}
        common=sorted(set.intersection(*(set(c) for c in clocks.values())))
        if len(common)!=matched['common_popup_free_turns']:
            raise ValueError('Timing samples differ from the matched comparison')
        for arm,r in matched['arms'].items():
            values=[(t,clocks[arm][t]) for t in common]
            pooled_turns[arm].extend(values)
            r['timing']=timing(values)
            if set(r['services'])-catalogue:
                raise ValueError('An observed Service has no catalogue entry')
            by_type={s:r['services'].get(s,{}).get('active_chain_turns',0) for s in sorted(types)}
            r['service_turns']=by_type
            r['ordinary_service_turns']=sum(n for s,n in by_type.items() if s not in excluded)
            totals[arm].update(by_type)
            counts=dict(weak_foundations=r['no_usable_owned_base_at_foundation'])
            counts['service_interruptions']=sum(r['service_interruptions'].values())
            counts['service_resumptions']=sum(r['service_resumptions'].values())
            for family,placement in r['placement_by_quarter'].items():
                counts[family+'_founded']=placement['founded']
                counts[family+'_supplied_at_foundation']=placement['owned_base']
            for family,q in r['quarters'].items():
                for metric in ('complete','working_base','mapped_customer','working_base_and_customer','stage2_chain_physical'):
                    counts[family+'_'+metric]=q[metric]
            for key,n in (r['last_supplier_losses'] or {}).items():
                counts['last_supplier_losses_'+key]=n
            for state,n in decisions(root/str(seed)/arm).items():
                counts['builder_contracts_'+state.lower()]=n
            r['counts']=counts
            pooled_counts[arm].update(counts)
            if arm=='proxy-t200':
                r['planned_sole_suppliers']=planned_supply(root/str(seed)/arm)
                reviews=site_reviews(root/str(seed)/arm)
                targeted=[f for f in reviews['foundations'] if 'target' in f]
                r['active_target_foundations']=dict(total=len(targeted),exact=reviews['exact_foundations'],
                    different_site_with_base=sum(e['plot']!=e['target'] and e['base']>0 for e in targeted))
        matches[seed]=matched
    pooled={a:dict(services=dict(totals[a]),counts=dict(pooled_counts[a]),ordinary_service_turns=sum(
        n for s,n in totals[a].items() if s not in excluded),timing=timing(pooled_turns[a]))
        for a in totals}
    return dict(seeds_requested=seeds,matched_seeds=list(matches),by_seed=matches,pooled=pooled)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    print(json.dumps(summarize(parser.parse_args().root),indent=2))
