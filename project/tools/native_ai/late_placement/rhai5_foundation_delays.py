"""Compare Workshop v5.222's own starts and finishes for every district.

K243 records placement and K215 records completion of a tracked plan.
The plan registry is session-local. Use only uninterrupted 50-turn
windows and keep the first Production evidence separate from both events.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from statistics import median

from driver import load
from full_game_results import native_rows, segments
from vocabulary_outcomes import RHAI5_PLACEMENT


COMPLETED = re.compile(
    r'K215 T(\d+) P(\d+) (DISTRICT_\w+)~00c~(\d+),(\d+)~1fu~(\d+)~1ky~(\d+)')
FREED = re.compile(
    r'K232 T(\d+) P(\d+) (.+?) (DISTRICT_\w+)~00c~(\d+),(\d+)~1cl~(\d+)~1cm~.*?(DISTRICT_\w+)')


def removal_history(lines,seats):
    """Track Workshop releases separately from delayed starts and pillage.

    In v5.222 FreeRecv logs K232 after the old district has disappeared.
    K233 means it stayed. The desired replacement can differ from the
    next foundation actually placed. Match age and coordinates so a second
    attempt on the same tile cannot inherit the first attempt's outcome.
    """
    starts=set()
    pending={}
    released=[]
    for line in lines:
        if 'RH_m028:' not in line:
            continue
        if match:=RHAI5_PLACEMENT.search(line):
            turn,player,city,kind,x,y=match.groups()
            if int(player) not in seats:
                continue
            key=(int(player),city,int(x),int(y))
            event=pending.pop(key,None)
            if event is not None:
                event.update(next_foundation=kind,next_turn=int(turn))
            starts.add((*key,kind,int(turn)))
        elif match:=FREED.search(line):
            turn,player,city,kind,x,y,age,rival=match.groups()
            key=(int(player),city,int(x),int(y))
            if (*key,kind,int(turn)-int(age)) not in starts:
                continue
            entry=dict(player=int(player),city=city,x=int(x),y=int(y),district=kind,
                       turn=int(turn),age=int(age),desired=rival,next_foundation=None,next_turn=None)
            released.append(entry)
            pending[key]=entry
    return dict(placements=len(starts),quarter_placements=sum(k[-2].startswith('DISTRICT_CSC_') for k in starts),
                removed=len(released),removed_quarters=sum(e['district'].startswith('DISTRICT_CSC_')
                for e in released),events=released)


def placements(lines,seats):
    """Join on the original start turn, owner, district and both coordinates."""
    starts,finished={},{}
    for line in lines:
        if 'RH_m028:' not in line:
            continue
        if match:=RHAI5_PLACEMENT.search(line):
            t,p,city,kind,x,y=match.groups()
            if int(p) in seats:
                starts[int(p),kind,x,y,int(t)]=(city,'~1ig~' in line,'40 percent off now' in line)
        elif match:=COMPLETED.search(line):
            end,p,kind,x,y,t,age=match.groups()
            if int(end)-int(t)==int(age):
                finished[int(p),kind,x,y,int(t)]=int(end)
    return starts,finished


def review_delays(lines, seats, through):
    """Join the Quarter watcher to the next completed review of its own city.

    Gameplay emits both receipts in callback order. A review earlier on
    the same turn cannot have consumed the new state. Leave 12 turns for a
    normal review, exclude transfers before observation, and keep missing
    reviews explicit. A city can react to several events in one review.
    """
    reviews=defaultdict(list)
    changes=defaultdict(list)
    sites=[]
    for sequence,line in enumerate(lines):
        if 'CSC_LOCAL_CUE_REVIEW\t' in line:
            t,p,c,*_=line.split('CSC_LOCAL_CUE_REVIEW\t',1)[1].split()
            reviews[int(p),int(c)].append((int(t),sequence))
        elif 'CSC_QUARTER_WATCH_SITE\t' in line:
            fields=line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split()
            row=dict(s.split('=',1) for s in fields if '=' in s)
            pid,cid,turn,plot=(int(row[k]) for k in ('player','city','turn','plot'))
            if row['event']=='ownership-change':
                changes[plot].append((turn,sequence))
            if pid in seats and row['event'] in ('foundation','completion') and turn<=through-12:
                sites.append((turn,sequence,pid,cid,plot,row))
    for t,seq,pid,cid,plot,row in sites:
        nxt=next((z for z in reviews[pid,cid] if z>(t,seq)),None)
        transfer=next((z for z in changes[plot] if z>(t,seq)),None)
        if transfer and (not nxt or transfer<nxt):
            continue
        yield dict(turn=t,player=pid,city=cid,plot=plot,event=row['event'],
                   wait=nxt[0]-t if nxt else None,working_base=int(row['baseWorking'])>0,
                   district=row.get('quarterType'))


def review_summary(rows):
    def counts(group):
        waits=[r['wait'] for r in group if r['wait'] is not None]
        return dict(events=len(group),observed=len(waits),median=median(waits) if waits else None,
                    by_next_turn=sum(n<=1 for n in waits),five_or_more=sum(n>=5 for n in waits),
                    ten_or_more=sum(n>=10 for n in waits))
    result={}
    for event in ('foundation','completion'):
        group=[r for r in rows if r['event']==event]
        result[event]=dict(all=counts(group),working_base=counts([r for r in group if r['working_base']]))
    return result


def folder_reviews(folder):
    seats=set(load(folder/'source.json')['original_ai'])
    through=load(folder/'protocol.json')['turn']
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        yield from review_delays(stream,seats,through)


def followup_orders(folder):
    """Find the next city selection after a matching Quarter completion.

    K215 supplies the event date and K243 the city name. The separate
    gameplay watcher records supply at that exact plot. A selection can
    follow COMPLETED on the same turn, so preserve CSV order. Track the
    selected item's own contract within the same controller session.
    """
    source=load(folder/'source.json')
    width=source['map_signature'][0]
    through=load(folder/'protocol.json')['turn']
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        starts,finished=placements(stream,set(source['original_ai']))
    # This receipt is printed when Civ reads an active player preference.
    # Early starts can trigger Builder contracts even before the first such
    # request. Include this check before blaming a Builder win on Lite.
    builder_reads=set()
    reviews=defaultdict(list)
    completion_order={}
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for sequence,line in enumerate(stream):
            if 'CSC_LIGHT_STRATEGY_QUERY\t' in line:
                turn,player,item=line.split('CSC_LIGHT_STRATEGY_QUERY\t',1)[1].split()
                if item=='UNIT_BUILDER':
                    builder_reads.add((int(turn),int(player)))
            elif 'CSC_LOCAL_CUE_REVIEW\t' in line:
                turn,player,city=line.split('CSC_LOCAL_CUE_REVIEW\t',1)[1].split()[:3]
                reviews[int(player),int(city)].append((int(turn),sequence))
            elif 'CSC_QUARTER_WATCH_SITE\t' in line and 'event=completion' in line:
                fields=line.split('CSC_QUARTER_WATCH_SITE\t',1)[1].split()
                event=dict(s.split('=',1) for s in fields if '=' in s)
                key=tuple(int(event[k]) for k in ('player','city','plot','turn'))
                completion_order[key]=sequence
    sites={(r['player'],r['plot'],r['district'],r['turn']):r
           for r in folder_reviews(folder) if r['event']=='completion'}
    matched={}
    for key,end in finished.items():
        player,kind,x,y,_=key
        site=sites.get((player,int(x)+width*int(y),kind,end))
        if site and key in starts:
            matched[player,starts[key][0],end,kind]=site
    for part in segments(folder,through+1):
        pending={}
        submitted={}
        last_choice={}
        for row in native_rows([part],'AI_CityBuild.csv'):
            if len(row)<7 or not row[1].isdigit():
                continue
            turn,pid,city,item=int(row[0]),int(row[1]),row[2],row[5]
            if item=='SUBMITTED' and len(row)>9 and row[4].startswith('CONTRACT '):
                for candidate in row[6:9]:
                    if candidate.startswith(('UNIT_','BUILDING_','DISTRICT_','PROJECT_')):
                        submitted[pid,city,row[4],candidate]=turn
            elif item=='COMPLETED' and len(row)>8:
                site=matched.get((pid,city,turn,row[8]))
                if site:
                    # Measure the final production stint only. The city may
                    # have paused this district since its first nomination.
                    # A reload loses the earlier order and starts a new window.
                    start,kind=last_choice.get((pid,city),(None,None))
                    active=start if kind==site['district'] and start<turn else None
                    first_review=None
                    if active is not None:
                        end=completion_order[pid,site['city'],site['plot'],turn]
                        # The turn review runs before the city picks its next
                        # item. On the completion turn, compare callback order
                        # in Lua.log so a post-completion review never counts.
                        first_review=next((t for t,seq in reviews[pid,site['city']]
                                           if active<t and (t,seq)<(turn,end)),None)
                    pending[pid,city]=dict(site,selected=active,construction_review=first_review)
            elif item.startswith(('UNIT_','BUILDING_','DISTRICT_','PROJECT_')):
                last_choice[pid,city]=turn,item
                site=pending.pop((pid,city),None)
                if site:
                    request=submitted.get((pid,city,row[-1],item))
                    queried=None
                    if item=='UNIT_BUILDER' and request is not None:
                        queried=any((t,pid) in builder_reads for t in range(request,turn+1))
                    yield dict(**site,city_name=city,chosen=item,source=row[6],
                               decision=turn,submitted=request,builder_read=queried)


def followup_summary(rows):
    def counts(items):
        windows=[r for r in items if r['selected'] is not None]
        leads=[r['turn']-r['submitted'] for r in items
               if r['submitted'] is not None and r['submitted']<r['turn']]
        # A request on the same turn as a review is only a possible
        # opportunity. The two logs have no common intra-turn clock.
        prior=[r for r in windows if r['submitted'] is not None and r['submitted']<r['turn']]
        return dict(matched=len(items),same_turn=sum(r['turn']==r['decision'] for r in items),
                    already_submitted=len(leads),median_lead=median(leads) if leads else None,
                    submitted_one_or_two_turns_early=sum(n<=2 for n in leads),
                    final_selection_matched=len(windows),
                    finished_within_two=sum(r['turn']-r['selected']<=2 for r in windows),
                    reviewed_during_work=sum(r['construction_review'] is not None for r in windows),
                    earlier_contract_with_window=len(prior),
                    submitted_by_selection=sum(r['submitted']<=r['selected'] for r in prior),
                    reviewed_by_submission=sum(r['construction_review'] is not None and
                                               r['construction_review']<=r['submitted'] for r in prior),
                    builder_contracts=sum(r['builder_read'] is not None for r in items),
                    builder_contracts_with_active_read=sum(r['builder_read'] is True for r in items),
                    by_source=dict(Counter(r['source'] for r in items)),
                    by_item=dict(Counter(r['chosen'] for r in items)))
    return dict(all=counts(rows),working_base=counts([r for r in rows if r['working_base']]))


def opening_orders(folder):
    """Where does an ordinary foundation wait in its first 10 or 25 turns?

    K243 identifies the district and plot. The city log only names its
    type. Exclude a Workshop release inside this window and stop at K215
    so a replacement or later repair cannot count toward the original.
    Several foundations can observe the same city decision. Report how
    many sites saw a choice, never sum these as empire production totals.
    """
    seats=set(load(folder/'source.json')['original_ai'])
    parts=list(segments(folder,load(folder/'protocol.json')['turn']+1))
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        starts,finished=placements(stream,seats)
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        releases=removal_history(stream,seats)['events']
    freed={(r['player'],r['district'],str(r['x']),str(r['y']),r['turn']-r['age']):r['turn']
           for r in releases}
    events=defaultdict(list)
    for row in native_rows(parts,'AI_CityBuild.csv'):
        if len(row)<7 or not row[1].isdigit() or int(row[1]) not in seats:
            continue
        city=events[int(row[1]),row[2]]
        if row[5].startswith(('UNIT_','DISTRICT_','BUILDING_','PROJECT_')):
            city.append((int(row[0]),'selection',row[5]))
        elif row[5]=='SUBMITTED' and len(row)>8 and row[8].startswith('DISTRICT_'):
            city.append((int(row[0]),'request',row[8]))
    for key,(name,ordinary,_) in starts.items():
        player,district,_,_,start=key
        if not ordinary or start>200:
            continue
        for horizon in (10,25):
            end=start+horizon
            if not any(lo<=start and end<hi for _,lo,hi in parts) or freed.get(key,end+1)<=end:
                continue
            complete=finished.get(key,end+1)
            seen={(event,item) for t,event,item in events[player,name] if start<=t<=end and t<complete}
            yield dict(horizon=horizon,quarter=district.startswith('DISTRICT_CSC_'),
                       submitted=('request',district) in seen,selected=('selection',district) in seen,
                       completed=complete<=end,other_request=any(e=='request' and k!=district for e,k in seen),
                       other_selection=any(e=='selection' and k!=district for e,k in seen))


def opening_summary(rows):
    def counts(group):
        missing=[r for r in group if not r['submitted'] and not r['selected']]
        return dict(starts=len(group),submitted=sum(r['submitted'] for r in group),
                    selected=sum(r['selected'] for r in group),completed=sum(r['completed'] for r in group),
                    neither=len(missing),neither_with_other_district_request=sum(r['other_request'] for r in missing),
                    neither_with_other_selection=sum(r['other_selection'] for r in missing))
    return {horizon:{label:counts([r for r in rows if r['horizon']==horizon and r['quarter']==quarter])
                     for label,quarter in [('quarters',True),('other_ordinary',False)]} for horizon in (10,25)}


def observe(folder):
    seats=set(load(folder/'source.json')['original_ai'])
    end=load(folder/'protocol.json')['turn']
    parts=list(segments(folder,end+1))
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        starts,finished=placements(stream,seats)
    owners=defaultdict(set)
    for row in native_rows(parts,'AI_CityBuild.csv'):
        if len(row)>5 and row[1].isdigit():
            owners[row[2]].add(int(row[1]))
    queue=defaultdict(list)
    for row in native_rows(parts,'City_BuildQueue.csv'):
        if len(row)>6 and row[3].startswith('DISTRICT_') and float(row[2])>0:
            queue[row[1],row[3]].append((int(row[0]),float(row[4]),float(row[5])))
    for key,(city,ordinary,discount) in starts.items():
        pid,kind,x,y,start=key
        if not any(lo<=start and start+50<hi for _,lo,hi in parts):
            continue
        done=finished.get(key)
        delay=done-start if done is not None else None
        # City_BuildQueue lacks player and plot. Only split the wait when
        # the city has a single owner and its production crosses the cost
        # on exactly the completion turn observed at the original plot.
        first=None
        if delay is not None and delay<=50 and owners[city]=={pid}:
            work=[r for r in queue[city,kind] if start<=r[0]<=done]
            if [t for t,amount,cost in work if amount>=cost>0]==[done]:
                first=work[0][0]-start
        yield dict(district=kind,ordinary=ordinary,discount=discount,delay=delay,first_production=first)


def summary(rows):
    completed=[r['delay'] for r in rows if r['delay'] is not None]
    matched=[r for r in rows if r['first_production'] is not None]
    return dict(starts=len(rows),discount=sum(r['discount'] for r in rows),
                finished={t:sum(delay<=t for delay in completed) for t in (10,25,50)},
                matched=len(matched),
                median_to_first_production=median(r['first_production'] for r in matched) if matched else None,
                median_first_to_last_inclusive=median(r['delay']-r['first_production']+1 for r in matched) if matched else None)


def report(folders):
    folders=list(folders)
    reviews=[r for folder in folders for r in folder_reviews(folder)]
    orders=[r for folder in folders for r in followup_orders(folder)]
    openings=[r for folder in folders for r in opening_orders(folder)]
    rows=[r for folder in folders for r in observe(folder)]
    others=[r for r in rows if not r['district'].startswith('DISTRICT_CSC_')]
    return dict(next_review=review_summary(reviews),next_order=followup_summary(orders),
                opening_orders=opening_summary(openings),
                quarters=summary([r for r in rows if r['district'].startswith('DISTRICT_CSC_')]),
                others=summary(others),ordinary_others=summary([r for r in others if r['ordinary']]),
                by_type={kind:summary([r for r in rows if r['district']==kind])
                         for kind in sorted({r['district'] for r in rows})})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders',type=Path,nargs='+')
    print(json.dumps(report(parser.parse_args().folders),indent=2))
