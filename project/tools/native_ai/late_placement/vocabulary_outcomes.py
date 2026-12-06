"""Join signed site hints to UI previews, subsequent native contracts and Quarter foundations."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re


# RHAI5 v5.32 emits K243 after its direct planner has founded a district.
# The city key and map coordinates identify the chosen footprint; ~1i6~
# carries the selected district's final score in this version of the log.
RHAI5_PLACEMENT = re.compile(
    r'K243 T(\d+) P(\d+) (.+?) (DISTRICT_\w+)~00c~(\d+),(\d+)~[^|]*\| ~1i6~(-?[\d.]+)')


def read(folder):
    source=json.loads((folder/'source.json').read_text())
    seats=set(source['original_ai'])
    width=source['map_signature'][0] if source.get('map_signature') else None
    active={}
    by_review={}
    records=[]
    foundations=[]
    qualified_reviews=[]
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_RHAI5_LAYOUT_REVIEW\t' in line:
                t,p,c,d,count,first,target,gain=line.split('CSC_RHAI5_LAYOUT_REVIEW\t',1)[1].split()
                if int(p) in seats:
                    qualified_reviews.append(dict(turn=int(t),player=p,city=c,district=d,count=int(count),
                                                  example=int(first),target=int(target),gain=int(gain)))
            elif 'CSC_FLOOR_REVIEW\t' in line:
                t,p,c,d,_,_,_,_,_=line.split('CSC_FLOOR_REVIEW\t',1)[1].split()
                old=active.pop((p,c,d),None)
                if old is not None:
                    old['until']=int(t)
            elif 'CSC_VOCAB_SITE\t' in line:
                t,p,c,name,d,plot,gain,margin,floor,rules,*rival=line.split('CSC_VOCAB_SITE\t',1)[1].split()
                if int(p) not in seats:
                    continue
                row=dict(turn=int(t),player=p,city=c,name=name,district=d,plot=int(plot),gain=int(gain),
                         margin=int(margin),rules=rules.split(','),until=None,bids=[])
                active[p,c,d]=row
                by_review[t,p,c,d]=row
                records.append(row)
            elif width and 'RH_m028:' in line and 'K243 T' in line:
                match=RHAI5_PLACEMENT.search(line)
                if match:
                    turn,p,name,d,x,y,score=match.groups()
                    plot=int(x)+width*int(y)
                    for row in active.values():
                        if row['gain']<=0 or (row['player'],row['name'])!=(p,name) or row['district']==d:
                            continue
                        # Same-city choices are opportunities to trace. A
                        # placement on the offered tile specifically consumes
                        # it. Other placements can coexist with that Quarter.
                        row.setdefault('other_rhai5_placements',[]).append(dict(
                            turn=int(turn),district=d,plot=plot,score=float(score),on_target=plot==row['plot']))
            elif 'CSC_VOCAB_NATIVE\t' in line:
                ui,t,p,c,name,d,plot,preview,rival,other,can,used,allowed=line.split('CSC_VOCAB_NATIVE\t',1)[1].split()
                row=by_review.get((t,p,c,d))
                if row and row['plot']==int(plot):
                    row['ui']=dict(turn=int(ui),preview=int(preview),rival=int(rival),
                                   other=int(other) if other!='-' else None,can=can=='true',
                                   used=int(used),allowed=int(allowed))
            elif 'CSC_QUARTER_WATCH_SITE\t' in line:
                fields=dict(item.split('=',1) for item in line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split() if '=' in item)
                if fields['event']!='foundation' or int(fields['player']) not in seats:
                    continue
                row=active.pop((fields['player'],fields['city'],fields['quarterType']),None)
                event=dict(turn=int(fields['turn']),plot=int(fields['plot']),base=int(fields['base']),
                           district=fields['quarterType'],player=fields['player'],city=fields['city'])
                if row:
                    row['foundation']=event['plot']
                    row['until']=event['turn']+1
                    event.update(target=row['plot'],name=row['name'])
                foundations.append(event)
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
        for fields in csv.reader(stream,skipinitialspace=True):
            if len(fields)<10 or fields[5]!='SUBMITTED' or 'DISTRICT_CSC_' not in fields[8]:
                continue
            t=int(fields[0])
            for row in records:
                if (row['player'],row['name'],row['district'])==(fields[1],fields[2],fields[8]) and (
                        row['turn']<=t and (row['until'] is None or t<row['until'])):
                    row['bids'].append((t,fields[9]))
    families=Counter()
    clue_counts=Counter()
    head_to_head=Counter()
    for row in records:
        families.update({rule.split('_')[1] for rule in row['rules']})
        clue_counts[len(row['rules'])]+=1
        ui=row.get('ui')
        if ui and ui['other'] is not None:
            # The rival was selected on the modeled *change*. This compares
            # both plots' complete private previews, including ordinary rules.
            difference=ui['preview']-ui['other']
            result='ahead' if difference>0 else 'behind' if difference<0 else 'tied'
            head_to_head[result]+=1
    script=folder/'local-gameplay.lua'
    observed_layouts=bool(qualified_reviews) or (script.is_file() and b'CSC_RHAI5_LAYOUT_REVIEW' in script.read_bytes())
    return dict(reviews=len(records),site_count=len({(r['district'],r['plot']) for r in records}),
                qualified_layout_reviews=len(qualified_reviews) if observed_layouts else None,
                qualified_reviews_with_positive_cue=sum(r['gain']>0 for r in qualified_reviews) if observed_layouts else None,
                qualified_layouts=qualified_reviews,
                families=dict(families),clues_per_review=dict(sorted(clue_counts.items())),
                target_vs_modeled_rival=dict(head_to_head),native_previews=sum('ui' in r for r in records),
                eligible=sum(r.get('ui',{}).get('can',False) for r in records),
                reviews_with_submissions=sum(bool(r['bids']) for r in records),
                exact_foundations=sum(e.get('target')==e['plot'] for e in foundations),
                foundations=foundations,records=records)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--details',action='store_true')
    args=parser.parse_args()
    report=read(args.folder)
    if not args.details:
        report.pop('records')
        report.pop('qualified_layouts')
    print(json.dumps(report,indent=2))
