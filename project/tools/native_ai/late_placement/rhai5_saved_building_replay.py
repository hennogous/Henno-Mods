"""Compare building cues or observe a district from a qualified RHAI5 midgame save."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import shutil
import sqlite3
import time
from contextlib import closing
from types import SimpleNamespace

from driver import (HERE, HeldProcess, NativeSession, launch, load, lua, make_probe_controller,
                    native_inventory, read, require, restore_preferences, sha, write_json)
from economy_factorial import development_package_files, native_profile, rhai5_stack_options, select_stack
from full_game_controller.checkpoint import archive_autosave_window
from full_game_controller.discovery import query_states
from lightweight_guidance import observe_endpoint_trade, observers, ready_buyer_sql, ready_producer_sql, verify_modules
from mature_guidance_replay import replace
from surviving_observer import finish


BUYER_SIGN = ('localBuyer','favoredBuyer')
FUTURE_SELLER = ('afterCompletion','beforeCompletion')
FOUNDATION_CUE = ('afterCompletion','districtCue')
DISTRICT_WINDOW = ('windowIdle','districtWindow')
LIVE_SUPPLIER = ('pairedSupply','tradeGuard')
CLOSE_TRADE = ('ordinaryTrade','closeTrade')
BUYER_WINDOW = ('ordinaryBuyer','buyerWindow')
PREPARATION = ('districtCue','legalBuyer','prepareBuyer')
EARLY_BUYER = ('prepareBuyer','prepare48')
LATER_BUYER = ('laterIdle','laterBuyer')
PAIRED_START = ('laterIdle','pairedStart')
FINISH_REVIEW = ('pairedStart','finishReview')
EARLY_WORKER = ('normalWorker','earlyWorker')
REPAIR = ('repairIdle','repairSeller')
PRIORITY = {'range6':None,'range96':96,'range240':240}
PRIORITY_PAIRS = (('range6','range96'),('range96','range240'))
DISTRICT_PAIRS = (FUTURE_SELLER,FOUNDATION_CUE,DISTRICT_WINDOW,LIVE_SUPPLIER,CLOSE_TRADE,BUYER_WINDOW,EARLY_WORKER,EARLY_BUYER,LATER_BUYER,REPAIR,PAIRED_START,FINISH_REVIEW,
                  *PRIORITY_PAIRS,*zip(PREPARATION,PREPARATION[1:]))
DISTRICT_ARMS = {name for pair in DISTRICT_PAIRS for name in pair}
SERIES = {'series':('control','trait','both'), 'stage3-series':('control','stage3','trait3'),
          'fresh-series':('fresh12','fresh48'), 'buyer-series':('buyer12','buyer48'),
          'preparation-series':PREPARATION,
          'early-buyer-series':EARLY_BUYER,
          'later-buyer-series':LATER_BUYER,
          'paired-start-series':PAIRED_START,
          'finish-review-series':FINISH_REVIEW,
          'district-window-series':DISTRICT_WINDOW,
          'live-supplier-series':LIVE_SUPPLIER,
          'close-trade-series':CLOSE_TRADE,
          'buyer-window-series':BUYER_WINDOW,
          'priority-series':tuple(PRIORITY),
          'worker-series':EARLY_WORKER,
          'repair-series':REPAIR,
          'buyer-sign-series':BUYER_SIGN,'future-series':FUTURE_SELLER,'foundation-series':FOUNDATION_CUE}


class ReplaySession(NativeSession):
    """Allow a busy end-of-turn console to answer before returning to the menu."""
    def close(self, **callbacks):
        port=getattr(self.controller,'discovery_port',4318)

        def discover(required=None):
            return port,query_states(port,timeout=20)

        self.discover=self.controller.state_discovery=discover
        super().close(**callbacks)


def observe_planner_access(session, out):
    """Check the Lua boundary before proposing a planner handoff.

    A table visible inside the Workshop's console is useful for research.
    CSC can depend only on interfaces available in its own gameplay context.
    Read both without calling, replacing or importing any Workshop function.
    """
    probe="""
local shared=ExposedMembers and ExposedMembers.RH
local planner=type(shared)=='table' and shared.RH_DPL or nil
print('CSC_PLANNER_ACCESS',type(RH_DPL),type(RH_DPL and RH_DPL.City),
    type(RH_DPL and RH_DPL.Put),type(shared),type(planner),
    type(ExposedMembers and ExposedMembers.RH_DPL))
"""
    _,states=session.discover(required='CSC_AI_BakersGameplay')
    results={}
    for state in ('CSC_AI_BakersGameplay','RH_m028'):
        if state in states:
            results[state]=session.controller.cmd(probe,state,'planner-visibility-'+state)
    write_json(out/'planner-visibility.json',results)


def archive_building_trees(raw, out, seats, start, end, *, district_requests=False):
    """Keep the request tree's trigger, decoded item and validation steps for this replay."""
    with raw.open(encoding='utf-8-sig',errors='replace') as source, out.open('w',encoding='utf-8',newline='') as target:
        rows=csv.reader(source,skipinitialspace=True)
        writer=csv.writer(target)
        writer.writerow(next(rows))
        for row in rows:
            if len(row)<7 or not row[0].isdigit() or not row[1].isdigit():
                continue
            building=row[2].startswith('City ') and row[3] in ('Build City Building','Build Trigger Building')
            district=district_requests and row[3] in ('Build City District','Build Trigger District')
            if start<=int(row[0])<=end and int(row[1]) in seats and (building or district):
                writer.writerow(row)


def unfinished_districts(folder, seats, start, end):
    """Compare the first district request, actual production and completion at the saved sites."""
    by_city=defaultdict(list)
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as source:
        for row in csv.reader(source,skipinitialspace=True):
            if len(row)<7 or not row[0].isdigit() or not row[1].isdigit() or not start<=int(row[0])<=end:
                continue
            key=int(row[1]),row[2]
            if len(row)>9 and row[5]=='SUBMITTED' and row[8].startswith('DISTRICT_'):
                by_city[key].append(dict(turn=int(row[0]),item=row[8],action='submitted',score=row[9]))
            elif row[5].startswith('DISTRICT_'):
                by_city[key].append(dict(turn=int(row[0]),item=row[5],action='selected',source=row[6]))
    samples=defaultdict(dict)
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as source:
        for line in source:
            if 'PlotInfo: CSC_SELLER_FOUNDATION\t' not in line:
                continue
            t,p,c,name,plot,kind,ready,progress,cost,current,value,identity=(
                line.split('CSC_SELLER_FOUNDATION\t',1)[1].split())
            if int(p) in seats and start<=int(t)<=end:
                samples[int(p),int(c),name,kind][int(t)]=dict(plot=int(plot),identity=int(identity),
                    complete=ready=='true',production=float(progress),cost=float(cost),current=current,preview=value)
    result=[]
    for (pid,cid,name,kind),series in sorted(samples.items()):
        initial=series.get(start)
        if not initial or initial['complete']:
            continue
        # RHAI5 can shift a foundation. Stop crediting the original site
        # at the first relocation, replacement or missing observation.
        same={}
        for t in range(start,end+1):
            row=series.get(t)
            if not row or (row['plot'],row['identity'])!=(initial['plot'],initial['identity']):
                break
            same[t]=row
        last=max(same)
        result.append(dict(player=pid,city_id=cid,city=name,district=kind,plot=initial['plot'],
            district_id=initial['identity'],last_same_site=last,
            opening_production=initial['production'],cost=initial['cost'],
            first_in_queue=next((t for t,v in same.items() if v['current']==kind),None),
            first_progress=next((t for t,v in same.items() if v['production']>initial['production']),None),
            completed=next((t for t,v in same.items() if v['complete']),None),
            previews={t:v['preview'] for t,v in same.items() if not v['complete']},
            district_choices=[r for r in by_city[pid,name] if r['turn']<=last]))
    require(result,'No saved unfinished district found in the survey')
    return result


def supply_history(folder, seats, start, end):
    """Separate a recruitment signal, its native query and a working supplier."""
    offers,queries,orders=[],[],[]
    series=defaultdict(dict)
    sampled=set()
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as source:
        for line in source:
            if 'PlotInfo: CSC_FOUNDATION_SUPPLY_END\t' in line:
                sampled.add(int(line.rsplit('\t',1)[1]))
            elif 'PlotInfo: CSC_FOUNDATION_SUPPLY\t' in line:
                t,p,c,q,plot,resource,imp,state,distance,done=line.split('CSC_FOUNDATION_SUPPLY\t')[1].split()
                if int(p) in seats and start<=int(t)<=end:
                    series[int(p),int(c),int(q),int(plot),int(resource)][int(t)]=(
                        state,int(distance),int(imp),done=='true')
            elif 'CSC_LITE_FOUNDATION_WORKER\t' in line:
                t,p,c,q=map(int,line.split('CSC_LITE_FOUNDATION_WORKER\t')[1].split())
                if p in seats and start<=t<=end:
                    offers.append([t,p,c,q])
            elif 'CSC_LIGHT_STRATEGY_QUERY\t' in line and 'UNIT_BUILDER' in line:
                t,p,_=line.split('CSC_LIGHT_STRATEGY_QUERY\t')[1].split()
                if int(p) in seats and start<=int(t)<=end:
                    queries.append([int(t),int(p)])
    require(set(range(start,end))<=sampled and series,'Missing supplier observations')
    with (folder/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
        for row in csv.reader(stream,skipinitialspace=True):
            if len(row)>6 and row[5]=='UNIT_BUILDER' and row[0].isdigit() and row[1].isdigit() and (
                    int(row[1]) in seats and row[2] not in ('PURCHASE','FAITH PURCHASE') and start<=int(row[0])<=end):
                orders.append([int(row[0]),int(row[1]),row[2],row[6]])
    return dict(offers=offers,player_queries=queries,orders=orders,
                deposits=[dict(player=p,city=c,quarter=q,plot=plot,resource=r,observations=rows)
                          for (p,c,q,plot,r),rows in sorted(series.items())])


def district_windows(folder, seats, start, end):
    """Separate the six-turn eligibility window, native read and orders.

    The category strategy can help a rival district in another city. Count
    that spillover alongside initial-site progress in unfinished_districts.
    Restrict both arms to fully observed turns before the final snapshot.
    """
    from rhai5_foundation_delays import native_rows, placements
    lines=read(folder/'Lua.log').splitlines()
    starts,_=placements(lines,seats)
    opened,queries=[],[]
    for line in lines:
        for key,events in (('CSC_LITE_DISTRICT_WINDOW',opened),('CSC_LITE_DISTRICT_READ',queries)):
            if key+'\t' in line:
                t,p,c,value=line.split(key+'\t',1)[1].split()
                if int(p) in seats and start<=int(t)<end:
                    events.append([int(t),int(p),int(c),value])
    requests,orders=Counter(),Counter()
    for row in native_rows([(folder,start,end)],'AI_CityBuild.csv'):
        if len(row)<7 or not row[1].isdigit() or int(row[1]) not in seats or row[2] in ('PURCHASE','FAITH PURCHASE'):
            continue
        if row[5]=='SUBMITTED' and len(row)>8 and row[8].startswith('DISTRICT_'):
            requests[row[8]]+=1
        if row[5].startswith('DISTRICT_'):
            orders[row[5]]+=1
    return dict(windows=opened,reads=queries,requests=requests,selections=orders,
                foundations=Counter(kind for _,kind,_,_,t in starts if start<=t<end))


def check_deliveries(left,right):
    """Verify two normal Lite pins share a position, observers and Workshop profile."""
    for data in (left,right):
        require(data.get('paired_building_observer') and data.get('workshop_customer_observer')
                and data.get('delivery') and data.get('first_building')=='afterCompletion'
                and 'exchange_budget' not in data, 'Expected a passive Workshop delivery replay')
    require({k:v for k,v in left.items() if k!='delivery'}==
            {k:v for k,v in right.items() if k!='delivery'},'Replay window, observers or initial state differ')
    a,b=left['delivery'],right['delivery']
    require(a.keys()==b.keys() and set(a)=={'CSC_AI_Lite.lua','CSC_Q_ALL_AI_Lite.sql',
            'ModSupport_RHAI5_Lite.sql','Civ Supply Chains.modinfo'} and
            {k for k in a if b[k]!=a[k]} in ({'CSC_AI_Lite.lua'}, {'CSC_Q_ALL_AI_Lite.sql'},
                                             {'CSC_AI_Lite.lua','CSC_Q_ALL_AI_Lite.sql'}),
            'Expected a change to the Lua planner or the native Lite rules')


def compare(pair, variants=('one','two'), *, delivery=False):
    """Follow primary and secondary offers through recommendations, requests and physical queues."""
    # Autoplay also operates the returning human observer. Its cities can
    # appear in UI previews but are ineligible for CSC city-local guidance.
    # Match the original major-AI seats used by the full-game comparison.
    seats=set(load(pair.parent/'source.json')['original_ai'])
    second_slot=variants==('one','two')
    opening_pair=delivery or variants in (PAIRED_START,FINISH_REVIEW,CLOSE_TRADE,BUYER_WINDOW)
    buyers=variants in (('buyer12','buyer48'),BUYER_SIGN,EARLY_BUYER)
    later=variants[1] in ('stage3','trait3','fresh48')
    require(delivery or second_slot or buyers or variants in (*DISTRICT_PAIRS,
                                       ('control','seller'),('seller','both'),('control','stage3'),
                                       ('control','trait3'),('fresh12','fresh48'),
                                       ('control','trait'),('trait','both')),
            'Change just one building mechanism in each comparison')
    observations = {}
    candidates = set()
    primary_candidates=set()
    eligible=set()
    damage=defaultdict(lambda:defaultdict(dict))
    tips={}
    samples = {}
    resolved_services = {}
    service_links = {}
    for arm in variants:
        completed = load(pair/arm/'result.json')
        inputs = completed['inputs']
        require(inputs==load(pair/arm/'inputs.json'), 'Changed replay inputs')
        if delivery:
            require(arm.startswith('delivery-') and load(pair/arm/'session-closed.json')['verified']
                    and load(pair/arm/'preferences-restored.json')['verified'],'Replay still open')
        elif not second_slot:
            require(inputs['first_building']==arm and not inputs['secondary'], 'Wrong first-building variant')
            # A leader list reaches unmarked cities as well. Include every
            # legal first producer in either arm, even when both buildings
            # are still missing and the ordinary closer never publishes.
            catalogue=load(pair/arm/'preference.json')
            target='buyers' if buyers or variants in (PREPARATION[1:],LATER_BUYER) else 'later_producers' if later else 'producers'
            buildings={item for item, in catalogue[target]}
            if opening_pair:
                buildings.update(item for item, in catalogue['opening_buyers'])
            if variants in (REPAIR,CLOSE_TRADE):
                buildings.update(item for item, in catalogue['later_producers'])
        windows = defaultdict(dict)
        stamps = set()
        resolved_services[arm] = set()
        service_links[arm] = defaultdict(set)
        tips[arm]={}
        for line in read(pair/arm/'Lua.log').splitlines():
            if 'CSC_MILESTONE_SERVICE_END\t' in line:
                stamp,_,unknown = map(int,line.split('CSC_MILESTONE_SERVICE_END\t',1)[1].split())
                if unknown==0:
                    resolved_services[arm].add(stamp)
            elif 'CSC_MILESTONE_SERVICE_LINK\t' in line:
                stamp,pid,_,_,kind,seller,buyer = line.split('CSC_MILESTONE_SERVICE_LINK\t',1)[1].split()
                if int(pid) in seats:
                    service_links[arm][int(stamp)].add((pid,kind,seller,buyer))
            if 'PlotInfo: CSC_BUILDING_COMPETITION_SAMPLE\t' in line:
                stamps.add(int(line.rsplit('\t',1)[1]))
            elif 'PlotInfo: CSC_BUILD_TIPS\t' in line:
                stamp,pid,cid,_=map(int,line.split('CSC_BUILD_TIPS\t',1)[1].split())
                tips[arm][pid,cid,stamp]=[]
            elif 'PlotInfo: CSC_BUILD_TIP\t' in line:
                stamp,pid,cid,rank,item,score=line.split('CSC_BUILD_TIP\t',1)[1].split()
                tips[arm][int(pid),int(cid),int(stamp)].append(dict(rank=int(rank),item=item,score=int(score)))
            elif (variants==REPAIR or delivery) and 'PlotInfo: CSC_DAMAGED_BUILDING\t' in line:
                stamp,pid,cid,city,item,plot=line.split('CSC_DAMAGED_BUILDING\t',1)[1].split()
                if int(pid) in seats and (delivery or item in buildings):
                    key=(int(pid),int(cid),city,item)
                    damage[arm][key][int(stamp)]=int(plot)
                    # Keep the held-up prerequisite even when the queue
                    # never lets the city bid on this particular repair.
                    candidates.add(key)
            if 'PlotInfo: CSC_BUILDING_COMPETITION\t' in line:
                stamp,pid,cid,city,building,primary,second,legal,value,working = line.split('COMPETITION\t',1)[1].split()
                if int(pid) not in seats:
                    continue
                key = (int(pid),int(cid),city,building)
                windows[key][int(stamp)] = (primary,second,legal,value,working)
                if primary==building:
                    primary_candidates.add(key)
                if (delivery or not second_slot and building in buildings) and legal=='true' and working!='true':
                    eligible.add(key)
                if second!='-' and second==building:
                    require(delivery or arm in ('two',*FINISH_REVIEW,*LIVE_SUPPLIER,*CLOSE_TRADE,*BUYER_WINDOW),'An arm without two slots published a secondary cue')
                    candidates.add(key)
        require(set(range(inputs['start'],inputs['end']))<=stamps,'Missing a building preview turn in '+arm)
        samples[arm]=stamps
        observations[arm]=windows
    left,right=variants
    arms=[load(pair/name/'inputs.json') for name in variants]
    require(arms[0].get('surviving_observer',False)==arms[1].get('surviving_observer',False),
            'Choose the same return-seat policy for both arms')
    sql_trial=buyers or variants in PRIORITY_PAIRS or variants in (('control','trait'),('seller','both'),('control','stage3'),('control','trait3'),
                           ('fresh12','fresh48'))
    fixed,changed=('script','sql') if sql_trial else ('sql','script')
    if delivery:
        check_deliveries(*arms)
    else:
        require(all(arms[0][key]==arms[1][key] for key in ('save','start','end','source_script',fixed))
            and (variants in (*PRIORITY_PAIRS,EARLY_BUYER,FINISH_REVIEW,DISTRICT_WINDOW,CLOSE_TRADE) or left in ('seller',*PREPARATION[:-1])
                 or arms[0]['script']==arms[0]['source_script'])
            and arms[1][changed]!=arms[0][changed],
            'Replays must share one position and differ only by the selected policy')
    common={t for t in samples[left] & samples[right] if arms[0]['start']<=t<=arms[0]['end']}
    result=[]
    buyer_orders={}
    for arm in variants:
        with (pair/arm/'AI_CityBuild.csv').open(encoding='utf-8-sig',errors='replace') as stream:
            city_log=[r for r in csv.reader(stream,skipinitialspace=True) if len(r)>2 and r[0].isdigit()
                      and r[1].isdigit() and int(r[0]) in common]
        with (pair/arm/'City_BuildQueue.csv').open(encoding='utf-8-sig',errors='replace') as stream:
            queue=[r for r in csv.reader(stream,skipinitialspace=True) if len(r)>3 and r[0].isdigit() and int(r[0]) in common]
        if variants in (BUYER_SIGN,BUYER_WINDOW):
            # A leader preference applies across the empire. Count direct
            # city orders even where no CSC building cue was ever visible.
            # A purchase lacks a city name here, so retain it separately.
            buyer_types={item for item, in load(pair/arm/'preference.json')['buyers']}
            buyer_orders[arm]=[
                dict(turn=int(r[0]),player=int(r[1]),city=r[2],building=r[5],source=r[6])
                for r in city_log if len(r)>6 and int(r[1]) in seats and r[5] in buyer_types]
        for key in sorted(candidates | primary_candidates | eligible):
            pid,cid,city,building=key
            facts=observations[arm][key]
            rows={t:v for t,v in facts.items() if t in common}
            submissions=[dict(turn=int(r[0]),value=r[9]) for r in city_log
                         if len(r)>9 and (int(r[1]),r[2],r[5],r[7])==(pid,city,'SUBMITTED',building)]
            # A purchase substitutes PURCHASE for the city name. Recover
            # the city from that player's building contract, never from a
            # coincident change in the building preview in another city.
            contracts={r[4]:int(r[0]) for r in city_log if len(r)>9 and r[4].startswith('CONTRACT ')
                       and (int(r[1]),r[2],r[5],r[7])==(pid,city,'SUBMITTED',building)}
            purchases=[dict(turn=int(r[0]),contract=r[7]) for r in city_log if len(r)>7
                       and (int(r[1]),r[2],r[5])==(pid,'PURCHASE',building)
                       and r[7] in contracts and contracts[r[7]]<=int(r[0])]
            # The physical production log names the city, without its owner.
            # Share the name-level queue only for an unambiguous owner here.
            owners={int(r[1]) for r in city_log if r[2]==city}
            physical=[(int(r[0]),r[3]) for r in queue if r[1]==city] if owners=={pid} else None
            recommendations={turn:tips[arm][pid,cid,turn] for turn in sorted(rows) if (pid,cid,turn) in tips[arm]}
            # The AI may choose a Default Specialization item directly or
            # serve a previously accepted contract. Keep its source label.
            selections=[(int(r[0]),r[5],r[6],r[-1]) for r in city_log if len(r)>6 and
                        (int(r[1]),r[2])==(pid,city) and r[5].startswith(('BUILDING_','UNIT_','PROJECT_','DISTRICT_'))]
            result.append(dict(arm=arm,player=pid,city_id=cid,city=city,building=building,
                observed_turns=len(rows),secondary_turns=sum(v[1]==building for v in rows.values()),
                **({'operating_dates':sorted(t for t,v in rows.items() if v[4]=='true'),
                    'cancelled_dates':[int(r[0]) for r in city_log if len(r)>7 and
                        (int(r[1]),r[2],r[7])==(pid,city,building) and r[5].startswith('CANCEL')]} if delivery else {}),
                primary_turns=sum(v[0]==building for v in rows.values()),
                **({'live_forecasts':{t:float(v[3]) for t,v in rows.items() if building in v[:2]
                       and v[2]=='true' and v[3]!='nil' and v[4]!='true'}} if opening_pair else {}),
                legal_turns=sum(v[2]=='true' for v in rows.values()),
                **({'damage_by_turn':{t:plot for t,plot in damage[arm][key].items() if t in rows},
                    'legal_repair_turns':[t for t in damage[arm][key] if t in rows and rows[t][2]=='true'],
                    'functioning_after_damage':[t for t,v in rows.items() if v[4]=='true' and
                        damage[arm][key] and t>min(damage[arm][key])]}
                   if variants==REPAIR or delivery and key in damage[arm] else {}),
                # A pre-existing attachment can keep its saved amount even
                # when the SQL loaded a different value for new attachments.
                # Keep actual values so a pair of +4 cues cannot pass for a
                # matched comparison of the requested +12 and +48.
                active_previews={t:float(v[3]) for t,v in rows.items()
                                 if v[0]==building and v[2]=='true' and v[3]!='nil' and v[4]!='true'},
                **({'future_previews':{t:float(v[3]) for t,v in rows.items()
                     if v[0]==building and v[2]=='false' and v[3]!='nil' and v[4]!='true'}}
                   if variants==FUTURE_SELLER else {}),
                positive_preview_turns=sum(float(v[3])>0 for v in rows.values() if v[3]!='nil'),
                working_turns=sum(v[4]=='true' for v in rows.values()),submissions=submissions,
                native_recommendations=recommendations,selected_items=selections,
                purchases=purchases,physical_queue=physical))
    # Building snapshots begin on the paused save. Service effects are
    # observed after each turn, including the last turn before return.
    # Preserve the original windows of the older published trials.
    service_window=set(range(arms[0]['start']+1,arms[0]['end']+1)) if delivery else common
    service_sample=service_window & resolved_services[left] & resolved_services[right]
    require(service_sample,'No common resolved Service turns in the matched building replay')
    service_turns={arm:dict(Counter(link[1] for t in service_sample for link in service_links[arm][t]))
                   for arm in variants}
    matched=[]
    if buyers or variants in (('control','stage3'),('fresh12','fresh48')):
        for key in sorted(eligible):
            a,b=observations[left][key],observations[right][key]
            # Require a live difference on the same turn for the same
            # legal, still-unbuilt building. Keep empty results reportable.
            def live(v,amount):
                return v[0]==key[3] and v[2]=='true' and v[4]!='true' and v[3]!='nil' and float(v[3])==amount
            alternate=12 if variants==BUYER_SIGN else 48
            turns=sorted(t for t in common & a.keys() & b.keys() if live(a[t],12) and live(b[t],alternate))
            if turns:
                matched.append(dict(player=key[0],city_id=key[1],city=key[2],building=key[3],turns=turns))
    count_key='eligible_buyers' if buyers or variants in (PREPARATION[1:],LATER_BUYER) else 'eligible_later_producers' if later else 'eligible_first_producers'
    if variants==REPAIR:
        count_key='eligible_producers'
    if opening_pair:
        count_key='eligible_opening_buildings'
    match_key='matched_buyer_amounts' if buyers else 'matched_producer_amounts'
    if variants in (CLOSE_TRADE,BUYER_WINDOW):
        # Measure the delta on the same still-legal building, including
        # grandfathered +12 buyers and trades in the second slot.
        match_key='matched_trade_increases'
        for key in sorted(eligible):
            if variants==BUYER_WINDOW and key[3] not in buyer_types:
                continue
            a,b=observations[left][key],observations[right][key]
            turns=[]
            for t in sorted(common & a.keys() & b.keys()):
                if all(key[3] in v[:2] and v[2]=='true' and v[3]!='nil' and v[4]!='true'
                       for v in (a[t],b[t])) and float(b[t][3])-float(a[t][3])==96:
                    turns.append(t)
            if turns:
                matched.append(dict(player=key[0],city_id=key[1],city=key[2],building=key[3],turns=turns))
    if variants==BUYER_SIGN:
        match_key='same_local_buyer_amounts'
    district_results={}
    if variants in DISTRICT_PAIRS:
        district_results={arm:unfinished_districts(pair/arm,seats,arms[0]['start'],arms[0]['end']) for arm in variants}
    timing={}
    if variants==FINISH_REVIEW:
        from rhai5_foundation_delays import review_delays, review_summary
        for arm in variants:
            lines=read(pair/arm/'Lua.log').splitlines()
            # TurnBegin samples are comparable through the last full turn.
            # A receipt records the request. The actual survey can run later
            # when another city already occupies the urgent review slot.
            rows=list(review_delays(lines,seats,max(common)))
            timing[arm]=dict(requests=sum('CSC_LITE_QUARTER_COMPLETED\t' in line for line in lines),
                             reviews=review_summary(rows),events=rows)
    return dict(shared_save=arms[0]['save'],observed_turns=sorted(common),
                **({'district_windows':{arm:district_windows(pair/arm,seats,arms[0]['start'],arms[0]['end'])
                                         for arm in variants}} if variants==DISTRICT_WINDOW else {}),
                **({'completion_timing':timing} if timing else {}),
                distinct_secondary_offers=len(candidates) if second_slot or opening_pair or variants==LIVE_SUPPLIER else 0,
                **({'supply':{arm:supply_history(pair/arm,seats,arms[0]['start'],arms[0]['end'])
                               for arm in variants}} if variants==EARLY_WORKER else {}),
                **({'unfinished_districts':district_results} if district_results else {}),
                **({'all_buyer_orders':buyer_orders} if buyer_orders else {}),
                **{match_key:matched,count_key:len(eligible)},
                building_comparisons=result,common_service_turns=sorted(service_sample),service_turns=service_turns)


def renew_foundations(script):
    """Use the same eligibility, timing and player-wide request in both replay lengths."""
    primary=read(HERE/'ai_lite_city_building_value.lua').encode()
    require(script.count(primary)==1,'Expected the original city investment policy')
    return script.replace(primary, primary+b'\n'+read(HERE/'ai_lite_rhai5_resume.lua').encode(),1)


def opening_policy(script, sql, trial):
    """Keep placement fixed. Test local starts first and the trait separately."""
    if trial==EARLY_BUYER[1]:
        # The previous Granary comparison started after its Mill, during a
        # Wonder, Trader and Neighborhood sequence. Change only the value
        # of a newly attached forecast in the earlier preparation window.
        prepared,sql=opening_policy(script,sql,EARLY_BUYER[0])
        return prepared,sql+ready_buyer_sql(48)
    if trial in DISTRICT_ARMS:
        anchor=read(HERE/'ai_lite_rhai5_resume.lua').encode()
        require(script.count(anchor)==1,'Expected the archived district renewal policy')
        if trial in CLOSE_TRADE:
            # Both sides have the same preparatory offers. Capture the
            # direct choices after the two-slot selector, before preparation.
            script=paired_start_policy(script,early=True)
            sql+=ready_buyer_sql(48)+b'\n'+read(HERE/'ai_lite_rhai5_close_trade.sql').encode()
            if trial==CLOSE_TRADE[1]:
                marker=b'servicePolicy.prepareBeforeCompletion=true'
                require(script.count(marker)==1,'Expected one paired preparation pass')
                module=read(HERE/'ai_lite_rhai5_close_trade.lua').encode()
                script=script.replace(marker,module+b'\n'+marker,1)
        if trial in BUYER_WINDOW:
            # Use the paired game's own save, including its live +48 rules.
            # Keep the controller's original callers unmodified. Only the
            # buyer writer can enable an extra private grade in this test.
            marker=read(HERE/'ai_lite_rhai5_paired_start.lua').encode()
            require(script.count(marker)==1 and b'servicePolicy.prepareBeforeCompletion=true' in script,
                    'Expected one early paired selector')
            sql+=b'\n'+read(HERE/'ai_lite_rhai5_close_trade.sql').encode()
            if trial==BUYER_WINDOW[1]:
                module=read(HERE/'ai_lite_rhai5_buyer_window.lua').encode()
                script=script.replace(marker,marker+b'\n'+module,1)
        if trial in LIVE_SUPPLIER:
            # Preserve the actual two-slot opening, all building amounts and
            # current guard precedence. Only extend the no-match path.
            require(b'CSC_AI_LITE_SECOND_READY_BUILDING' in script and
                    b'servicePolicy.prepareBeforeCompletion=true' in script,'Expected the paired profile')
            if trial==LIVE_SUPPLIER[1]:
                marker=b'local previousAdvance=servicePolicy.advanceChain'
                gate=b'guardClue(rows) or servicePolicy.guardThreshold(city,pid,d,rows)'
                require(script.count(marker)==script.count(gate)==1,'Expected one guard and buyer reader')
                new=read(HERE/'ai_lite_rhai5_live_supplier.lua').encode()
                script=script.replace(marker,new+b'\n'+marker,1)
                script=script.replace(gate,gate+b' or servicePolicy.liveGuard(city,pid,d,rows,snapshot)',1)
        if trial in DISTRICT_WINDOW:
            # Only a successful resume check opens the short category
            # preference. Never bind it to plans for unplaced districts.
            trigger=b'servicePolicy.wantDistrict(player,city,turn,q.DistrictType)'
            require(anchor.count(trigger)==1,'Expected one eligible Quarter renewal')
            window=read(HERE/'ai_lite_rhai5_district_window.lua').encode()
            if trial==DISTRICT_WINDOW[0]:
                window=window.replace(b'local publish=true',b'local publish=false')
            linked=anchor.replace(trigger,trigger+b'\n                        servicePolicy.tryDistrictWindow(player,city,turn,district,q)')
            script=script.replace(anchor,window+b'\n'+linked,1)
            sql+=b'\n'+read(HERE/'ai_lite_rhai5_district_window.sql').encode()
        if trial in REPAIR:
            sql+=b'\n'+read(HERE/'ai_lite_rhai5_repair.sql').encode()
            if trial==REPAIR[1]:
                script=script.replace(anchor,anchor+b'\n'+read(HERE/'ai_lite_rhai5_repair.lua').encode(),1)
        if trial in LATER_BUYER or trial in FINISH_REVIEW:
            # Both arms expose the same steps and observer data. The
            # unassigned rules stay dormant until the buyer's city opts in.
            sql+=b'\n'+read(HERE/'ai_lite_rhai5_later_buyers.sql').encode()
            if trial==LATER_BUYER[1]:
                script=script.replace(anchor,anchor+b'\n'+read(HERE/'ai_lite_rhai5_later_buyers.lua').encode(),1)
            if trial in FINISH_REVIEW:
                # Reuse laterIdle's SQL, observer and opening. Both the extra
                # slot and the fallback for empty pairs belong to this arm.
                script=paired_start_policy(script)
                if trial==FINISH_REVIEW[1]:
                    # The listener shares wakeCity and wakeBuyers with the
                    # existing review pass. All forecast amounts stay fixed.
                    marker=b'local function improvementChanged(x,y)'
                    require(script.count(marker)==1,'Expected one responsive city review module')
                    listener=read(HERE/'ai_lite_rhai5_completion.lua').encode()
                    script=script.replace(marker,listener+b'\n'+marker,1)
        if trial==FUTURE_SELLER[1]:
            script=script.replace(anchor,anchor+b'\n'+read(HERE/'ai_lite_rhai5_future_seller.lua').encode(),1)
        if trial==FOUNDATION_CUE[1]:
            script=script.replace(anchor,anchor+b'\n'+read(HERE/'ai_lite_rhai5_foundation_cue.lua').encode(),1)
        if trial==EARLY_WORKER[1]:
            script=script.replace(anchor,anchor+b'\n'+read(HERE/'ai_lite_rhai5_early_worker.lua').encode(),1)
        if trial in PREPARATION[1:] or trial in PRIORITY:
            # Same private adjacency strength. First broaden eligibility,
            # then allow an otherwise idle slot in the buyer's own city.
            enabled=b'true' if trial=='prepareBuyer' else b'false'
            module=read(HERE/'ai_lite_rhai5_preparation.lua').encode()
            if trial in PRIORITY:
                # All three use the same gate and writer. Only the native
                # Amount varies, on new IDs reserved for existing foundations.
                require(module.count(b"'P_ANY_DISTRICT'")==1,'Expected one foundation rule')
                module=read(HERE/'ai_lite_rhai5_foundation_priority.lua').encode()+b'\n'+module.replace(
                    b"'P_ANY_DISTRICT'",b'priorityRule(district,pid)')
                amount=PRIORITY[trial]
                extra=read(HERE/'ai_lite_rhai5_foundation_priority.sql')
                sql+=b'\n'+extra.replace('__TOTAL__',str(amount) if amount else 'NULL').encode()
            policy=b'do\nlocal prepareLocalBuyer='+enabled+b'\n'+module+b'\nend\n'
            script=script.replace(anchor,anchor+b'\n'+policy,1)
        return script,sql
    if trial in BUYER_SIGN:
        return script,sql if trial==BUYER_SIGN[0] else sql+b'\n'+read(HERE/'ai_lite_rhai5_buyer_preference.sql').encode()
    if trial in ('buyer12','buyer48'):
        # Both arms inherit the saved follow-through policy, including the
        # original leader preference. Only newly attached city-local buyer
        # forecasts can receive the higher amount. Compare live previews.
        return script,sql if trial=='buyer12' else sql+ready_buyer_sql(48)
    require(trial in ('control','seller','trait','both','stage3','trait3','followthrough','fresh12','fresh48'),
            'Unknown building test')
    if trial=='followthrough':
        # Only the actions that changed a real production decision in the
        # turn-100 experiment. The extra empty-pair signal stays out.
        script=renew_foundations(script)
    if trial in ('stage3','fresh12','fresh48'):
        # Diagnostic only. Probe a 4x range on the already gated next seller
        # in Faras and Qasr Ibrim. Keeping the yield registry and its weight
        # identical preserves the old save and all district and job scores.
        # No player bonus, no change to Mills, Workshops or customer cues.
        amount=12 if trial=='fresh12' else 48
        sql+=f"""
UPDATE ModifierArguments SET Value = '{amount}'
WHERE Name = 'Amount' AND ModifierId IN (
    SELECT 'CSC_AI_READY_' || BuildingType
    FROM CSC_AI_LightInvestments WHERE Role = 'producer' AND Stage = 3
);
""".encode()
    if trial in ('seller','both'):
        primary=read(HERE/'ai_lite_city_building_value.lua').encode()
        require(script.count(primary)==1,'Source needs the original local closers')
        script=script.replace(primary,primary+b'\n'+read(HERE/'ai_lite_rhai5_first_building.lua').encode(),1)
    if trial in ('trait','both','trait3','followthrough'):
        preference=read(HERE/'ai_lite_rhai5_producer_preference.sql')
        if trial=='trait3':
            # Apply the same preference to Stage 3 only. The comparison
            # shares the +12 baseline with the local +48 range probe.
            require(preference.count('AND Stage = 2;')==1, 'Unexpected producer preference template')
            preference=preference.replace('AND Stage = 2;','AND Stage = 3;')
        sql+=b'\n'+preference.encode()
    return script,sql


def check_preference(user,out,trial):
    """A saved-game replay must actually load the selected SQL before autoplay."""
    from rhai5_workshop_profile import LOCAL_SELLER_TRIALS
    with closing(sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        producers=db.execute("""SELECT DISTINCT BuildingType FROM CSC_AI_LightInvestments
            WHERE Role='producer' AND Stage=2 ORDER BY 1""").fetchall()
        later=db.execute("""SELECT DISTINCT BuildingType FROM CSC_AI_LightInvestments
            WHERE Role='producer' AND Stage=3 ORDER BY 1""").fetchall()
        loaded=db.execute("""SELECT Item FROM AiFavoredItems JOIN AiLists USING (ListType)
            WHERE ListType='CSC_AI_RH_FIRST_PRODUCERS' AND System='Buildings'
            AND LeaderType='TRAIT_LEADER_MAJOR_CIV' AND Favored=1 ORDER BY 1""").fetchall()
        has_first=trial in ('trait','both','followthrough','buyer12','buyer48',*BUYER_SIGN) or trial in DISTRICT_ARMS or trial in LOCAL_SELLER_TRIALS
        expected=producers if has_first else []
        if trial=='trait3':
            expected=later
            require(expected,'No later producers in this game')
        require(producers and loaded==expected,
                'Saved-game Buildings list differs from this replay')
        # The activated amount must also appear on the city's potential yield
        # in the observer log before interpreting a missing nomination.
        amounts=db.execute("""SELECT DISTINCT CAST(i.Stage AS INTEGER), CAST(a.Value AS INTEGER)
            FROM CSC_AI_LightInvestments i JOIN ModifierArguments a
            ON a.ModifierId='CSC_AI_READY_' || i.BuildingType AND a.Name='Amount'
            WHERE i.Role='producer' AND i.Stage IN (2,3) ORDER BY 1,2""").fetchall()
        if trial!='shared':
            value=48 if trial in BUYER_SIGN or trial in DISTRICT_ARMS else LOCAL_SELLER_TRIALS.get(trial,12)
            require(amounts==[(2,4 if trial in ('fresh12','fresh48') else value),
                              (3,48 if trial in ('stage3','fresh48') else value)],
                    'Unexpected Workshop producer amounts')
        catalogue=dict(producers=producers,later_producers=later,loaded=loaded,amounts=amounts)
        if trial in DISTRICT_WINDOW:
            signal=db.execute("""SELECT f.Item, f.Value, c.StringValue FROM AiFavoredItems f
                JOIN Strategy_Priorities p USING (ListType) JOIN StrategyConditions c USING (StrategyType)
                WHERE p.StrategyType='CSC_AI_RH_START' ORDER BY c.StringValue""").fetchall()
            require(signal==[('PSEUDOYIELD_DISTRICT',50,k) for k in ('CSC_AI_RH_START','CSC_AI_RH_STOP')],
                    'District priority missing in replay database')
            catalogue['district_priority']=signal
        if trial in REPAIR:
            gated=db.execute("""SELECT DISTINCT i.BuildingType
                FROM CSC_AI_LightInvestments i JOIN RequirementArguments a
                ON a.RequirementId='CSC_AI_READY_' || i.BuildingType || '_MISSING'
                WHERE i.Role='producer' AND i.Stage IN (2,3)
                AND a.Name='MustBeFunctioning' AND CAST(a.Value AS INTEGER)=1 ORDER BY 1""").fetchall()
            require(gated==sorted(set(producers+later)),'Missing producer function gate')
            catalogue['repairable']=gated
        if trial in LATER_BUYER or trial in FINISH_REVIEW:
            steps=db.execute("""SELECT DISTINCT Step, CAST(a.Value AS INTEGER)
                FROM CSC_AI_RH_CustomerSteps s LEFT JOIN ModifierArguments a
                ON a.ModifierId='CSC_AI_READY_' || s.Step AND a.Name='Amount' ORDER BY 1""").fetchall()
            require(steps and all(amount in (12,48) for _,amount in steps),'Missing customer forecast rules')
            catalogue.update(buyers=[[item] for item,_ in steps],step_amounts=steps)
            catalogue['opening_buyers']=db.execute("""SELECT DISTINCT BuildingType FROM CSC_AI_LightInvestments
                WHERE Role='customer' AND Stage=2 ORDER BY 1""").fetchall()
        if trial in PRIORITY:
            rules=dict(db.execute("""SELECT ModifierId, CAST(Value AS INTEGER)
                FROM ModifierArguments WHERE Name='Amount'
                AND ModifierId GLOB 'CSC_AI_VOC_*__R[1-6]_ANY_DISTRICT'"""))
            districts=db.execute("""SELECT DISTINCT DistrictType FROM CSC_AI_LightInvestments
                WHERE Role='producer' AND Stage=2""").fetchall()
            total=PRIORITY[trial]
            require(rules and rules=={f'CSC_AI_VOC_{q}__R{n}_ANY_DISTRICT':total//n if total else 6
                for q, in districts for n in range(1,7)}, 'Unexpected post-placement amounts')
            catalogue['foundation_rules']=rules
        if trial in ('buyer12','buyer48','prepareBoth',*BUYER_SIGN,*PREPARATION[1:],EARLY_BUYER[1],*LIVE_SUPPLIER,*CLOSE_TRADE,*BUYER_WINDOW):
            buyers=db.execute("""SELECT DISTINCT b.BuildingType, CAST(a.Value AS INTEGER)
                FROM CSC_AI_LightInvestments b LEFT JOIN ModifierArguments a
                ON a.ModifierId='CSC_AI_READY_' || b.BuildingType AND a.Name='Amount'
                WHERE b.Role='customer' AND b.Stage=2 AND NOT EXISTS (
                    SELECT 1 FROM CSC_AI_LightInvestments p
                    WHERE p.Role='producer' AND p.BuildingType=b.BuildingType)
                ORDER BY 1""").fetchall()
            expected_amount=48 if trial in ('buyer48','prepareBoth',EARLY_BUYER[1],*LIVE_SUPPLIER,*CLOSE_TRADE,*BUYER_WINDOW) else 12
            require(buyers and all(v==expected_amount for _,v in buyers),'Unexpected Stage 2 buyer forecasts')
            catalogue.update(buyers=[[item] for item,_ in buyers],buyer_amount=expected_amount)
        if trial in (*CLOSE_TRADE,*BUYER_WINDOW):
            rules=dict(db.execute("""SELECT ModifierId, CAST(Value AS INTEGER) FROM ModifierArguments
                WHERE Name='Amount' AND ModifierId GLOB 'CSC_AI_CLOSE_*'"""))
            require(rules=={'CSC_AI_CLOSE_'+item:96 for item, in producers+later+catalogue['buyers']},
                    'Unexpected local closing rules')
            catalogue.update(opening_buyers=catalogue['buyers'],closing_rules=rules)
        if trial in BUYER_SIGN:
            preferences=db.execute("""SELECT DISTINCT f.Item,l.ListType,f.Favored
                FROM AiLists l JOIN AiFavoredItems f USING(ListType)
                WHERE l.System='Buildings' AND l.LeaderType='TRAIT_LEADER_MAJOR_CIV'
                AND f.Item IN (SELECT BuildingType FROM CSC_AI_LightInvestments WHERE Role='customer' AND Stage=2)
                ORDER BY 1,2""").fetchall()
            added={item for item,name,flag in preferences if name=='CSC_AI_RH_FIRST_BUYERS' and flag}
            existing={item for item,name,_ in preferences if name!='CSC_AI_RH_FIRST_BUYERS'}
            missing={item for item,_ in buyers}-existing
            require(missing and added==(missing if trial==BUYER_SIGN[1] else set()),'Unexpected major buyer preferences')
            catalogue['buyer_preferences']=preferences
        write_json(out/'preference.json',catalogue)


def second_building_policy(script):
    """Reuse the previous second-slot implementation on both Workshop versions."""
    primary=read(HERE/'ai_lite_city_building_value.lua').encode()
    require(script.count(primary)==1 and b'CSC_LITE_SECOND_READY_BUILDING' not in script,
            'Expected one city building selector and no secondary attachment')
    return script.replace(primary, primary+b'\n'+read(HERE/'ai_lite_rhai5_second_building.lua').encode(),1)


def paired_start_policy(script, *, early=False):
    """Install the two immediate offers first. Preparations fill remaining slots."""
    script=second_building_policy(script)
    anchor=read(HERE/'ai_lite_rhai5_resume.lua').encode()
    require(script.count(anchor)==1,'Missing the Workshop foundation policy')
    prep=b'servicePolicy.prepareBeforeCompletion=true\n' if early else b''
    return script.replace(anchor,anchor+b'\n'+prep+read(HERE/'ai_lite_rhai5_paired_start.lua').encode(),1)


def exchange_observer(trace,budget):
    """Keep archived unadjusted observers byte-identical across old replays."""
    require(budget in (0,12,24), 'Use the neutral arm, two or four ordinary adjacency equivalents')
    anchor="        if c:GetID()==id and p:GetID()==owner then"
    require(trace.count(anchor)==1,'Workshop observer site boundary changed')
    diagnostic=read(HERE/'lite_exchange_cooperation.lua')
    return f'local exchangeBudget={budget}\n'+diagnostic+'\n'+trace.replace(anchor,anchor+"""
            local ok,delta=pcall(exchangeAdjustment,p,c,context,survey,row,site,turn)
            if ok then score=score+delta else print('CSC_EXCHANGE_ADJUSTMENT_FAULT',tostring(delta)) end""")


def trade_observer(parents=False, repairs=False):
    """Include the same prerequisites even on an earlier pin without the new SQL table."""
    survey=read(HERE/'observe_building_competition.lua')
    if repairs:
        survey='local CSC_OBSERVE_REPAIRS=true\n'+survey
    if not parents:
        return survey
    boundary='table.sort(types,'
    require(survey.count(boundary)==1,'Trade observer item list changed')
    # Read the stock prerequisite graph once before registering the observer.
    # The broader comparison set includes foreign hosts or unavailable
    # replacements so a rejected choice still has a visible legality reading.
    return survey.replace(boundary,"""do
    local buyers,steps={},{}
    for row in GameInfo.CSC_AI_LightInvestments() do
        if row.Role=='customer' and row.Stage<=3 then buyers[row.BuildingType]=true end
    end
    for row in GameInfo.BuildingPrereqs() do
        if buyers[row.Building] then steps[row.PrereqBuilding]=true end
    end
    for row in GameInfo.BuildingReplaces() do
        if steps[row.ReplacesBuildingType] then steps[row.CivUniqueBuildingType]=true end
    end
    for name in pairs(steps) do
        if not seen[name] and GameInfo.Buildings[name] then
            seen[name]=true
            types[#types+1]=GameInfo.Buildings[name]
        end
    end
end
"""+boundary)


def replay(source, receipt, manifest, end, extra, observe_foundation=None, first_building=None,
           resume_interest=False, *, handoff=None, test_delivery=False, surviving_observer=False, layouts=False,
           release_label=None, watch_trades=False, exchange_budget=None, watch_parents=False, watch_repairs=False,
           wonder_survey=None, recovered_pair=False):
    protocol = load(source/'protocol.json')
    pins = load(source.parent.parent/'study.json')['pins']
    require(release_label is None or (test_delivery and release_label.isalnum()),
            'A named release is only used for a package replay')
    require(not watch_trades or test_delivery, 'The matched trade census is for automatic-load profiles')
    require(not watch_parents or watch_trades, 'Prerequisites need the paired trade observer')
    require(not watch_repairs or watch_trades, 'Repairs need the paired trade observer')
    require(not wonder_survey or (watch_trades and release_label and not exchange_budget),
            'The Wonder survey needs a pinned passive delivery comparison')
    require(exchange_budget is None or (test_delivery and watch_trades and release_label),
            'Score diagnostics require a pinned Workshop replay with paired observations')
    if recovered_pair:
        # A recovered delivery already has a verified opening and an
        # eliminated observer. Reuse its exact return-seat procedure. Both
        # arms need to see growth through the second and third district slots.
        from lite_layout_replay import recovered_opening
        require(test_delivery and watch_trades and release_label and protocol.get('lite_release')
                and load(receipt).get('surviving_observer') and not layouts
                and exchange_budget is None and not wonder_survey,
                'Use a recovered packaged game and passive district observations')
        archive,start,digest = recovered_opening(source,receipt)
    elif layouts:
        from lite_layout_replay import recovered_opening, foundation_cases, trace_reviews, describe_replay
        require(not any((first_building,extra,resume_interest,handoff,test_delivery,surviving_observer))
                and observe_foundation is None, 'Observe the original placement policy on its own')
        archive,start,digest = recovered_opening(source,receipt)
        cases = foundation_cases(source,start,end)
    else:
        checkpoint = load(receipt)
        start,digest = checkpoint['turn'],checkpoint['sha256']
        # Recovery can rename the entire original run. Its signed-off save
        # stays with the receipt even if a new arm now occupies the old path.
        archive = receipt.parent/Path(checkpoint['archive']).name
        require(checkpoint['status']=='archived' and sha(archive)==digest
                and checkpoint['native_owner']==load(source/'session-owner.json')
                and checkpoint['opening_sha256']==protocol['shared_save'], 'Checkpoint provenance changed')
    buyer_sign=first_building in BUYER_SIGN
    future=first_building in DISTRICT_ARMS
    # A damaged Mill in the graded two-slot benchmark received five real
    # repair submissions. Reuse its exact city and normal +96 closer to
    # check whether a repair can win once the native request exists.
    graded_repair=first_building in REPAIR and protocol.get('workshop_trial')=='closeTrade'
    graded_delivery=test_delivery and protocol.get('workshop_trial')=='closeTrade'
    # A ModInUse save has a separate Lua entry and SQL action. It cannot
    # be authenticated by rebuilding the earlier concatenated test harness.
    # Replay only complete pins here. Older experiments below still rely
    # on the precise source versions their individual rewrites expect.
    packaged=bool(protocol.get('lite_release'))
    paired_source=layouts or graded_repair or graded_delivery or first_building in (*LIVE_SUPPLIER,*BUYER_WINDOW) or (
        test_delivery and protocol.get('workshop_trial')=='prepareBoth')
    if packaged:
        require(test_delivery and release_label and watch_trades and first_building=='afterCompletion'
                and not (layouts or handoff or extra or resume_interest or surviving_observer)
                and observe_foundation is None, 'Use a pinned trade replay on a packaged save')
    elif paired_source:
        require(protocol.get('workshop_trial')==('closeTrade' if layouts or graded_repair or graded_delivery else 'prepareBoth') and protocol.get('ready_producer_value')==48,
                'Use the original paired preparation save for this replay')
    elif buyer_sign or future:
        require(protocol.get('workshop_trial')=='seller48' and protocol.get('ready_producer_value')==48,
                'Expected the unchanged seller48 profile')
    require(protocol['mode']=='native' and protocol['rhai5']==pins['packages']['rhai5']['id'],
            'Expected the matching native Workshop profile')
    if not packaged:
        original_seller=((first_building or observe_foundation is not None)
            and protocol.get('ready_producer_value') is None and protocol['producer_value']==4)
        require((layouts or buyer_sign or future or protocol.get('ready_producer_value')==12 or original_seller)
                and protocol['ready_buyer_value']==(48 if paired_source else 12)
                and bool(protocol.get('rhai5_second_building'))==paired_source,
                'Unexpected saved RHAI5 building profile')
    # Start one census earlier when the later save already holds an attached
    # +4 forecast. Leave all first producers at the original +4 in both arms.
    fresh=first_building in ('fresh12','fresh48')
    if first_building in ('buyer12','buyer48'):
        require(protocol.get('workshop_trial')=='followthrough' and protocol.get('ready_producer_value')==12,
                'Use the supplied first-producer trial for the buyer comparison')
    # The T150 reload starts inside a disaster popup. From the last clean
    # receipt include the same T150–175 opportunity without a mid-run load.
    early_slots=(protocol.get('workshop_trial')=='followthrough' and not first_building
                 and observe_foundation is None and (start,end)==(125,175))
    # Shaat first has both districts on T221. The next save already has
    # the closing signal attached. Start before that and follow the buyer
    # through the loss of the original supplier on T239.
    final_seller = graded_delivery and watch_trades and (start,end)==(200,240)
    require(start<end<=protocol['turn'] and end-start<=(90 if recovered_pair else 50 if early_slots else 40 if fresh or buyer_sign or future or final_seller else 25),
            'Choose a short observed production window')
    require(not fresh or protocol.get('ready_producer_value') is None, 'Expected original +4 save')
    pair = source/f'building-slots-{start}-{end}'
    out = pair/('two' if extra else 'one')
    require(not resume_interest or observe_foundation is not None,'Choose a district to observe')
    if observe_foundation is not None:
        require(not extra and observe_foundation>=0,'Choose one existing foundation')
        suffix='-resume' if resume_interest else ''
        out=source/f'foundation-{observe_foundation}-{start}-{end}{suffix}'
    if packaged:
        from rhai5_delivery import LUA, SQL, recorded_profile
        opening=recorded_profile(source,protocol['lite_release'])
        script,sql=opening[LUA],opening[SQL]
    else:
        script = (source/'local-gameplay.lua').read_bytes()
        sql = (source/'vocabulary-connectors.sql').read_bytes()
        require(sha256(script).hexdigest()==protocol['gameplay_sha256'] and
                sha256(sql).hexdigest()==protocol['active_sha256'], 'Archived policy changed')
    if resume_interest:
        script=renew_foundations(script)
    if first_building:
        require(not extra and observe_foundation is None,'Run the first-building comparison separately')
        out=source/f'first-building-{start}-{end}'/first_building
        # On an original Lite control, normalize existing closers to +12
        # in every replay arm before isolating the new first-building rule.
        if not packaged and protocol.get('ready_producer_value') is None and not fresh:
            sql+=ready_producer_sql(12)
        if not packaged:
            script,sql=opening_policy(script,sql,first_building)
    if extra:
        script=second_building_policy(script)
    if layouts:
        script=trace_reviews(script,cases)
        survey='local layoutCases='+lua(cases)+'\n'+read(HERE/'observe_lite_layout.lua')
        out=source/f'layout-survey-{start}-{end}'
    identity = dict(save=digest, start=start, end=end, source_script=protocol['gameplay_sha256'],
                    sql=sha256(sql).hexdigest(), script=sha256(script).hexdigest(), secondary=extra)
    if packaged:
        identity['opening_release']=protocol['lite_release']
        identity['source_script']=identity['script']
    if recovered_pair:
        identity['surviving_observer']=True
    # Watch the same city's actual district and site comparison in every
    # delivery on these openings. City IDs can repeat in unrelated games.
    watched_cities={
        '8c3953f4dd99a559cc2c6997aa09fbe080c9affbf4b00bc0e94322f362c94f8c':(1,458758), # Nuri, T125
        'e3534b1e3454f70ab51f0dc9cd6925ee11b841ec2a704f7db5e149b37669c0e0':(4,524295), # A Coruña, T100
    }
    if end==89:
        # Matched material-removal trial. The recorded T87 Hub covered a
        # Bakers supplier at plot 1389. Record the competing sites in both
        # arms. Other windows from the same save keep their original inputs.
        watched_cities['4227d3cca7b53cc879b3cd4a4fa67da6adbab926039c4817c6909c61469b525b']=(1,131073)
    customer_trace=None
    if test_delivery and (digest in watched_cities or watch_trades):
        owner,city=watched_cities.get(digest,(-1,-1))
        other_city='local otherOwner,otherName\n'
        if (owner,city)==(1,458758):
            # Cempoala founded a Holy Site on 131 with room for a supplied
            # Tailors. It can be founded after the checkpoint; match its
            # native name during the pass rather than assigning a city ID.
            other_city="local otherOwner,otherName=3,'LOC_CITY_NAME_CEMPOALA'\n"
        # Both arms of the short paired-building replay need the competing
        # district sites in every city. Ordinary replays retain the two-city
        # filter and full games never load this diagnostic.
        scope='local observeAllTradeCities=true\n' if watch_trades else ''
        customer_trace=scope+f'local observedOwner,observedCity={owner},{city}\n'+other_city+read(HERE/'observe_workshop_customer_choice.lua')
        if (owner,city)==(1,131073):
            customer_trace+='\nlocal observedMaterialPlot=1389\n'+read(HERE/'observe_workshop_material_cost.lua')
        if exchange_budget is not None:
            customer_trace=exchange_observer(customer_trace,exchange_budget)
            identity['exchange_budget']=exchange_budget
        identity['workshop_customer_observer']=sha256(customer_trace.encode()).hexdigest()
    if watch_trades:
        identity['paired_building_observer']=sha256(trade_observer(watch_parents,watch_repairs).encode()).hexdigest()
    if wonder_survey:
        identity['supplier_observer']=sha256(wonder_survey.encode()).hexdigest()
    install = Path(pins['packages']['csc']['path'])
    if layouts:
        identity['layout_observer']=sha256(survey.encode()).hexdigest()
    if test_delivery:
        # Use the original, unmodified CSC entry and connector. Only the
        # gated actions introduced by the package can supply this profile.
        from rhai5_delivery import staged_profile
        require(first_building=='afterCompletion' and handoff is None and not extra,
                'Compare automatic loading with the matching direct control')
        pin=source.parent.parent/f'release-{release_label}' if release_label else None
        policy=staged_profile(install,source,pin)
        out=out.parent/(f'delivery-{release_label}' if release_label else 'sharedLiteDelivery')
        if watch_parents:
            out=out.with_name(out.name+'-parents')
        if watch_repairs:
            out=out.with_name(out.name+'-repairs')
        if wonder_survey:
            out=out.with_name(out.name+'-wonder')
        if exchange_budget is not None:
            out=out.with_name(out.name+f'-cooperation{exchange_budget}')
        identity['delivery']={path.name:sha256(data).hexdigest() for path,data in policy.items()}
    if first_building:
        identity['first_building']=first_building
    if surviving_observer:
        # Use the existing full-game controller's finite surviving-seat
        # operation from the same opening in every arm. A partial replay
        # with the original observer keeps its own folder and raw receipts.
        require(future and not test_delivery and handoff is None,
                'The alternate return seat is for matched district replays')
        identity['surviving_observer']=True
        out=out.parent.with_name(out.parent.name+'-survivor')/first_building
    if handoff is not None:
        # Diagnostic controller fixture only. The two runs use identical
        # CSC and Workshop files. Never reuse an ordinary result for a run
        # with the additional in-memory hold on the last planning slot.
        require(first_building==FUTURE_SELLER[0] and handoff['save']==digest,
                'The handoff needs the exact saved control')
        out=out.parent/'nativeHandoff'
        identity['handoff']=sha256(handoff['probe'].encode()).hexdigest()
    # The original follow-through spectator survives this window. Keep
    # controller popup recovery active even on a two-slot comparison. The
    # alternate surviving-seat loop can stall on a loaded disaster popup.
    continuous=fresh or buyer_sign or future or first_building in ('buyer12','buyer48') or (
        protocol.get('workshop_trial')=='followthrough' and observe_foundation is None)
    if continuous:
        # On the turn-125 opening, returning to the observer at 145 can
        # leave diplomacy active on the next handoff. Keep the original
        # return seat and give both arms one uninterrupted budget. The
        # observer samples every TurnBegin independently of the controller.
        identity['continuous_to_endpoint']=True
    if observe_foundation is not None:
        identity['foundation_plot']=observe_foundation
        if resume_interest:
            identity['resume_interest']=True
    if (out/'result.json').is_file():
        require(load(out/'result.json')['inputs']==identity and load(out/'session-closed.json')['verified'],
                'Existing result belongs to a different replay')
        return
    require(load(source/'session-closed.json')['verified'] and not native_inventory(), 'Game controller is in use')
    require(native_profile(Path(pins['binary']))==(pins['executable_sha256'],pins['core_sha256']), 'Game version changed')
    rh = pins['packages']['rhai5']
    require(development_package_files(Path(rh['path']))==rh['files'],'RHAI5 version changed')
    require(all(sha(install/name)==value for name,value in load(manifest).items()),'CSC qualification package changed')
    out.mkdir(parents=True)
    write_json(out/'inputs.json',identity)
    if not test_delivery:
        policy = {install/'Data/CSC_Q_ALL_AI_Connectors.sql':sql, install/'Lua_UI/AI/CSC_AI_BakersGameplay.lua':script}
    original = {path:path.read_bytes() if path.exists() else None for path in policy}
    for path, data in original.items():
        if data is not None:
            (out/(path.name+'.bak')).write_bytes(data)
    saves,user = Path(pins['saves']),Path(pins['userdata'])
    slot = saves/f'CSC_BUILDING_REPLAY_T{start}_{digest[:12]}.Civ6Save'
    if not slot.exists():
        shutil.copy2(archive,slot)
    require(sha(slot)==digest,'Native save slot differs from archived position')
    c = make_probe_controller(out,user_root=user)
    seats = load(source/'source.json')['original_ai']
    c.study_endpoint=end
    c.observer_warning_senders=seats
    c.allow_observer_warning_dismissal=c.allow_observer_first_meet_dismissal=True
    c.allow_observer_congress_review=c.allow_one_more_turn=True
    c.autoplay_interval_seconds=2700
    session=ReplaySession(out,c,inventory=native_inventory,hold=HeldProcess,write=write_json)
    endpoint=None
    try:
        for path, data in policy.items():
            replace(path,data)
        session.start(lambda:launch(SimpleNamespace(binary=Path(pins['binary'])),out))
        session.wait_context('MainMenu',600)
        enabled=('csc','rhai5')
        select_stack(session,out,[pins['packages'][key]['id'] for key in enabled],**rhai5_stack_options(pins,enabled))
        session.load_once(slot,sha256=digest,native_directory=saves,turn=start,
                          contexts=('GameCore_Tuner','PlotInfo','CSC_AI_BakersGameplay'),
                          eligibility=lambda:sha(slot)==digest,timeout=600)
        verify_modules(session,None,out,pins['core_sha256'])
        if test_delivery:
            # Distinguish missing manifest actions, missing gameplay bindings
            # and a deliberately disabled Workshop planner on a real load.
            _,states=session.discover(required='CSC_AI_BakersGameplay')
            visibility=c.cmd("""
local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
local setting=GameInfo.GlobalParameters and GameInfo.GlobalParameters['RH_DPLAN_ENABLED']
print('CSC_WORKSHOP_ENV',type(GameConfiguration and GameConfiguration.IsAnyMultiplayer),
    type(GameConfiguration and GameConfiguration.IsHotseat),type(ui and ui.IsSinglePlayer),
    tostring(setting and setting.Value),type(GameInfo.CSC_AI_LightInvestments))
""",'CSC_AI_BakersGameplay','workshop-load-environment')
            write_json(out/'workshop-environment.json',dict(bindings=visibility,
                       contexts=sorted(name for name in states if 'CSC_AI_Lite' in name)))
            for name in ('Modding.log','Database.log'):
                if (user/'Logs'/name).is_file():
                    shutil.copy2(user/'Logs'/name,out/name)
            log=read(user/'Logs/Lua.log')
            require('CSC_AI_Lite: CSC_LITE_WORKSHOP_START' in log
                    and 'CSC_AI_Lite: CSC_LITE_RESPONSIVE_REVIEWS_READY' in log
                    and 'CSC_AI_BakersGameplay: CSC_LITE_RESPONSIVE_REVIEWS_READY' not in log,
                    'Workshop profile did not initialize through its own gameplay action')
        if future:
            observe_planner_access(session,out)
        if customer_trace:
            response=c.cmd(customer_trace,'RH_m028','observe-workshop-customer-choice')
            require('CSC_WORKSHOP_CUSTOMER_TRACE_READY' in response,'Missing Workshop scoring observer')
        observers(c,seats)
        if wonder_survey:
            from lite_workshop_retention import check_weights
            with closing(sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
                write_json(out/'supplier-weights.json',check_weights(db,release_label))
            receipts=c.cmd(wonder_survey,'PlotInfo','observe-supplier-and-wonder')
            require('CSC_SUPPLY_REPLAY_CITY' in receipts and 'CSC_SUPPLY_REPLAY_DONE' in receipts,
                    'Could not survey the original supplier and competing Wonder sites')
        if handoff is not None:
            visibility=load(out/'planner-visibility.json')
            require('RH_m028' in visibility,'Workshop planner context unavailable')
            write_json(out/'recorded-winners.json',handoff['cases'])
            reply=c.cmd(handoff['probe'],'RH_m028','diagnostic-native-handoff')
            require('CSC_HANDOFF_INSTALLED' in reply,'Unable to install the handoff fixture')
        if layouts:
            ready='CSC_LAYOUT_READY'
        elif observe_foundation is None:
            survey=trade_observer(watch_parents,watch_repairs)
            if watch_trades:
                survey='local CSC_OBSERVE_PAIRED_BUILDINGS=true\n'+survey
            if first_building:
                check_preference(user,out,'prepareBoth' if test_delivery else first_building)
                survey='local CSC_OBSERVE_EMPTY_PAIRS=true\n'+survey
            if future:
                survey='local CSC_OBSERVE_FOUNDATIONS=true\n'+survey
            if first_building in EARLY_WORKER:
                survey='do\n'+read(HERE/'observe_foundation_supply.lua')+'\nend\n'+survey
            if first_building in LIVE_SUPPLIER:
                # Diagnostic coordinates stay in the UI reader. Both
                # gameplay policies run unchanged for every original AI.
                survey='do\n'+read(HERE/'observe_supplier_customer.lua')+'\nend\n'+survey
            if first_building in REPAIR:
                survey='local CSC_OBSERVE_REPAIRS=true\n'+survey
            if first_building in LATER_BUYER or first_building in FINISH_REVIEW:
                survey='local CSC_OBSERVE_CUSTOMER_STEPS=true\n'+survey
            ready='CSC_BUILDING_COMPETITION_READY'
        else:
            survey=f'local CSC_OBSERVED_FOUNDATION_PLOT={observe_foundation}\n'+read(HERE/'observe_founded_district.lua')
            ready='CSC_FOUNDATION_SURVEY_READY'
        # Each reader samples once before registering TurnBegin. A failed
        # initial read can still print READY. Stop before spending the whole
        # replay window gathering unusable data in that case.
        reply=c.cmd(survey,'PlotInfo','observe-production')
        require(ready in reply and not any(tag in reply for tag in
                ('CSC_BUILDING_COMPETITION_FAULT','CSC_FOUNDATION_SUPPLY_FAULT','CSC_FOUNDATION_SURVEY_FAULT','CSC_LAYOUT_FAULT')),
                'Native production survey did not complete its initial sample')
        launched=int(load(out/'launch-bootstrap.json')['time']*1e9)
        if surviving_observer or recovered_pair:
            finish(c,start,end,out)
        elif continuous or first_building or (observe_foundation is not None and not (source/'resumed.json').exists()):
            # Use a normal return to the original observer in a source
            # whose observer survived the measured window.
            if continuous:
                c.play_replay(end)
            else:
                for turn in range(start,end,5):
                    c.play(min(turn+5,end))
        else:
            finish(c,start,end,out)
        # A handoff can report the target turn before the save is flushed.
        auto=saves/'auto'/f'AutoSave_{end:04d}.Civ6Save'
        deadline=time.monotonic()+120
        while time.monotonic()<deadline and (not auto.is_file() or auto.stat().st_mtime_ns<launched):
            time.sleep(1)
        endpoint,=archive_autosave_window(saves,out/'endpoint-autosave',end,end,launched)
        require(endpoint['status']=='archived','Missing endpoint autosave')
        if customer_trace:
            observe_endpoint_trade(c,out)
    finally:
        try:
            if session.owner is not None and session.owner.poll() is None:
                session.close(restore_preferences=lambda:restore_preferences(c,out) if
                              (out/'original-preferences.json').is_file() else None,menu_timeout=600)
        finally:
            if not native_inventory():
                for path, data in reversed(list(original.items())):
                    current=path.read_bytes() if path.exists() else None
                    require(current in (policy[path],data), 'Installed package changed during the replay')
                    if data is None and current is not None:
                        # Only remove the exact temporary profile written
                        # by this arm, after restoring the pinned manifest.
                        require(test_delivery and current==policy[path],'Unowned temporary file')
                        path.unlink()
                    elif current!=data:
                        replace(path,data)
                # A load-time popup can stop the first production tick.
                # Preserve the underlying controller failure if no city
                # logs exist yet. A completed arm still needs all exports.
                for name in ('Lua.log','AI_CityBuild.csv','City_BuildQueue.csv'):
                    if (user/'Logs'/name).is_file() or endpoint is not None:
                        shutil.copy2(user/'Logs'/name,out/name)
                routes=user/'Logs/Game_TradeManager.csv'
                if routes.is_file():
                    shutil.copy2(routes,out/routes.name)
                if (user/'Logs/AI_Behavior_Trees.csv').is_file() or endpoint is not None:
                    archive_building_trees(user/'Logs/AI_Behavior_Trees.csv',out/'building-trees.csv',set(seats),start,end,
                                           district_requests=observe_foundation is not None or future)
    require(session.closed and load(out/'preferences-restored.json')['verified'],'Settings were not restored')
    log=read(out/'Lua.log')
    if layouts:
        stamps={int(line.rsplit('\t',1)[1]) for line in log.splitlines() if 'PlotInfo: CSC_LAYOUT_SAMPLE\t' in line}
        require(set(range(start,end))<=stamps and 'CSC_LAYOUT_FAULT' not in log,
                'Missing city survey during the placement replay')
        write_json(out/'layout-comparison.json',describe_replay(log,cases))
    if test_delivery:
        require('CSC_AI_Lite: CSC_LOCAL_CUE_REVIEW' in log
                and all(sha(install/name)==value for name,value in load(manifest).items()),
                'Missing normal city review or failed package restoration')
    if handoff is not None:
        require('CSC_HANDOFF_FAULT' not in log,'Unexpected handoff callback failure')
    if exchange_budget is not None:
        require('CSC_EXCHANGE_ADJUSTMENT_FAULT' not in log,'Workshop exchange diagnostic faulted')
    require(ready in log and 'CSC_BUILDING_COMPETITION_FAULT' not in log and 'CSC_FOUNDATION_SURVEY_FAULT' not in log and
            'CSC_LOCAL_CUE_FAULT' not in log and 'CSC_MILESTONE_SERVICE_FAULT' not in log,'Replay observer or policy faulted')
    if observe_foundation is not None:
        samples={int(line.split('\t',2)[1]) for line in log.splitlines() if
                 'PlotInfo: CSC_FOUNDATION_QUEUE\t' in line or 'PlotInfo: CSC_FOUNDATION_CHANGED\t' in line}
        require(set(range(start,end))<=samples,'Missing district observations during the replay')
    if first_building:
        if first_building in LIVE_SUPPLIER:
            stamps={int(line.split('CSC_SUPPLIER_CUSTOMER\t',1)[1].split()[0])
                    for line in log.splitlines() if 'PlotInfo: CSC_SUPPLIER_CUSTOMER\t' in line}
            require(set(range(start,end))<=stamps,'Missing supply and customer sample')
        samples={int(line.rsplit('\t',1)[1]) for line in log.splitlines()
                 if 'PlotInfo: CSC_BUILDING_COMPETITION_SAMPLE\t' in line}
        require(set(range(start,end))<=samples,'Missing first-building observations')
        if first_building in EARLY_WORKER:
            require('CSC_FOUNDATION_SUPPLY_FAULT' not in log,'Supplier observer failed')
            supply_history(out,set(seats),start,end)
    write_json(out/'result.json',dict(inputs=identity,endpoint=endpoint))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='Completed +12 Lite/RHAI5 source arm')
    parser.add_argument('receipt',type=Path,help='Midgame autosave receipt from that arm')
    parser.add_argument('manifest',type=Path,help='Pinned qualification-package.json')
    parser.add_argument('--end',type=int,required=True)
    parser.add_argument('--release-label',help='Use a frozen Lite release for the automatic-load replay')
    parser.add_argument('--watch-trades',action='store_true',help='Sample the same Stage 2/3 trades and cities in both delivery arms')
    parser.add_argument('--watch-parents',action='store_true',help='Include prerequisites of customer buildings in both arms')
    parser.add_argument('--watch-repairs',action='store_true',help='Mark existing damaged buildings separately from missing ones')
    parser.add_argument('--exchange-budget',type=int,choices=(0,12,24),
                        help='Short replay only. Cap extra Workshop site points on a working exchange.')
    parser.add_argument('--layouts',action='store_true',help='Observe city reach, ownership and site clues from an archived recovery')
    parser.add_argument('--surviving-observer',action='store_true',
                        help='Run an entire matched district series with a living return seat')
    parser.add_argument('--test-delivery',action='store_true',
                        help='Load the shared Lite files through ModInUse and check the gameplay context')
    parser.add_argument('--first-building',choices=['control','seller','trait','both','stage3','trait3',*SERIES],
                        help='Compare first investment signals from a save with a living observer')
    parser.add_argument('--observe-foundation',type=int,metavar='PLOT',
                        help='Run one passive replay of a placed district through its next production choices')
    parser.add_argument('--resume-interest',action='store_true',
                        help='Test a renewed Districts preference in the foundation replay')
    args=parser.parse_args()
    require(not args.watch_trades or args.test_delivery, 'Use --watch-trades with --test-delivery')
    require(not args.watch_parents or args.watch_trades, 'Use --watch-parents with --watch-trades')
    require(not args.watch_repairs or args.watch_trades, 'Use --watch-repairs with --watch-trades')
    if args.layouts:
        replay(**vars(args), extra=False)
        raise SystemExit(0)
    if args.surviving_observer:
        require(args.first_building in SERIES and set(SERIES[args.first_building])<=DISTRICT_ARMS,
                'Choose a district series for the surviving return seat')
    if args.test_delivery:
        require(args.first_building is None and args.observe_foundation is None and not args.resume_interest,
                'Use an independent automatic-load replay')
        replay(args.source,args.receipt,args.manifest,args.end,False,first_building='afterCompletion',
               test_delivery=True,release_label=args.release_label,watch_trades=args.watch_trades,
               exchange_budget=args.exchange_budget,watch_parents=args.watch_parents,watch_repairs=args.watch_repairs)
        raise SystemExit(0)
    if args.first_building in SERIES:
        require(args.observe_foundation is None and not args.resume_interest,
                'Measure unfinished districts in a separate replay')
        start=load(args.receipt)['turn']
        pair=args.source/f'first-building-{start}-{args.end}'
        if args.surviving_observer:
            pair=pair.with_name(pair.name+'-survivor')
        # The Workshop gives competing buildings a major-leader preference.
        # Test that registration with unchanged Lua first. Then hold the list
        # fixed and extend the local cue to pairs missing both buildings.
        stage3=args.first_building=='stage3-series'
        series=SERIES[args.first_building]
        for variant in series:
            print('First building',variant,flush=True)
            replay(args.source,args.receipt,args.manifest,args.end,False,first_building=variant,
                   surviving_observer=args.surviving_observer)
        # For later sellers both policies vary SQL relative to the same
        # baseline. For the opening series the last step changes Lua only.
        comparisons=(('control','stage3'),('control','trait3')) if stage3 else zip(series,series[1:])
        for variants in comparisons:
            write_json(pair/('-'.join(variants)+'.json'),compare(pair,variants))
        raise SystemExit(0)
    if args.observe_foundation is not None or args.first_building:
        replay(**vars(args),extra=False)
        raise SystemExit(0)
    for extra in (False,True):
        replay(**vars(args),extra=extra)
    start=load(args.receipt)['turn']
    pair=args.source/f'building-slots-{start}-{args.end}'
    comparison=compare(pair)
    write_json(pair/'comparison.json',comparison)
    print('Compared',comparison['distinct_secondary_offers'],'city/building offers',flush=True)
