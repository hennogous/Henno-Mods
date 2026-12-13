"""Replay a recorded district choice or supplier job under two frozen Lite policies."""
import argparse
from contextlib import closing
from pathlib import Path
import re
import shutil
import sqlite3
from types import SimpleNamespace

from driver import (HERE, HeldProcess, launch, load, lua, make_probe_controller, native_inventory,
                    read, require, restore_preferences, sha, write_json)
from economy_factorial import development_package_files, native_profile, rhai5_stack_options, select_stack
from lightweight_guidance import observers, verify_modules
from lite_release import LiteRelease
from resume_lite_supplier_trial import services
from rhai5_delivery import LUA, MANIFEST, SQL
from rhai5_saved_building_replay import ReplaySession


def check_policy(log):
    # The observer runs outside the Lite callback. Complete Service counts
    # can survive a Lua exception that disabled guidance for the whole game.
    # Apply the same gate to archived arms before reusing a comparison.
    for line in log.splitlines():
        if 'CSC_LOCAL_CUE_FAULT' in line or ('Runtime Error' in line and 'CSC_AI_Lite' in line):
            raise RuntimeError('Lite review failed: '+line)
    require('CSC_LOCAL_CUE_REVIEW\t' in log, 'No completed Lite reviews in this replay')


def district_outcome(log,start,end):
    states=[]
    previews=[]
    weighted={}
    owners={}
    for line in log.splitlines():
        if 'CSC_SUPPLY_REPLAY_OWNER\t' in line:
            turn,player,city,land=map(int,line.split('CSC_SUPPLY_REPLAY_OWNER\t',1)[1].split())
            owners[turn]=dict(player=player,city=city,landowner=land)
        elif 'CSC_SUPPLY_REPLAY_STATE\t' in line:
            turn,site,resource,improvement,pillaged=line.split('CSC_SUPPLY_REPLAY_STATE\t',1)[1].split()
            if start<=int(turn)<=end:
                states.append(dict(turn=int(turn),district_site=int(site),resource=int(resource),
                                   improvement=int(improvement),pillaged=pillaged=='true',
                                   **owners.get(int(turn),{})))
        elif 'CSC_SUPPLY_REPLAY_WEIGHTED\t' in line:
            turn,plot,value=line.split('CSC_SUPPLY_REPLAY_WEIGHTED\t',1)[1].split()
            weighted[int(turn),int(plot)]=value
        elif 'CSC_SUPPLY_REPLAY_SITE\t' in line:
            turn,_,plot,group,at_risk,known,_,ordinary,private=line.split('CSC_SUPPLY_REPLAY_SITE\t',1)[1].split('\t')
            if start<=int(turn)<=end:
                previews.append(dict(turn=int(turn),plot=int(plot),owned=group=='1',at_risk=at_risk=='true',
                                     known=known=='true',ordinary=ordinary,private=private.strip()))
    require(any(row['turn']==start for row in states) and any(row['turn']>=end-1 for row in states),
            'Missing supplier history around the decision')
    # Keep both previews separate. Their native prices differ. Older
    # surveys have no weighted read, which is distinct from a zero.
    for row in previews:
        row['weighted']=weighted.get((row['turn'],row['plot']))
    return dict(first_foundation=next((row for row in states if row['district_site']>=0),None),
                supplier_history=states,site_previews=previews)


def settlement_result(out, inputs, seats):
    """Reconcile pre-settlement data from a closed replay, including after a late UI handoff."""
    start,end=inputs['start'],inputs['end']
    case=inputs['case']
    first=case['settlement']+1
    require(load(out/'session-load-input.json')['sha256']==inputs['save']
            and all(sha(out/'lite-release'/k)==v for k,v in inputs['policy'].items())
            and load(out/'session-closed.json')['verified'] and load(out/'preferences-restored.json')['verified']
            and load(out/'live-status.json')['turn']==end, 'Verify settlement replay inputs or restoration')
    log=read(out/'Lua.log')
    check_policy(log)
    district=district_outcome(log,start,end)
    owners={r['turn']:r['player'] for r in district['supplier_history']}
    require(all(owners.get(t)==case['player'] for t in range(first,end)), 'Missing city after settlement')
    if case.get('secondary'):
        # A pre-settlement replay can only observe district alternatives
        # once the city exists. Check all interior readings after founding.
        for marker in ('CSC_SUPPLY_REPLAY_CITY', 'CSC_SECONDARY_CITY'):
            turns={int(t) for t in re.findall(marker+r'\s+(\d+)',log)}
            require(set(range(first,end))<=turns, 'Missing district survey after settlement')
    # TurnBegin sometimes ends one reading before the controller's stop
    # boundary. Use the same interior turns in both arms of the site test.
    counts=services([(out/'Lua.log',start+1,end-1)],set(seats))
    require(set(range(start+1,end))==set(counts['observed_turns']), 'Incomplete settlement readings')
    return dict(inputs=inputs,services=counts,district=district)


def compare(source, qualification, control, candidate, start, end, player, city, plot, district, ordinary,
            *, wonder=None, audit_queue=False, workshop_job=False, center=None, standalone_job=None,
            other_jobs=(), settlement=None, secondary_district=None):
    protocol = load(source/'protocol.json')
    pins = load(source.parent.parent/'study.json')['pins']
    seats = load(source/'source.json')['original_ai']
    enabled=['csc']
    if workshop_job:
        rh=pins['packages']['rhai5']
        require(not wonder and protocol.get('rhai5')==rh['id']
                and development_package_files(Path(rh['path']))==rh['files'],
                'Use the same subscribed Workshop package as the supplier save')
        enabled.append('rhai5')
    require(protocol.get('lite_release') and bool(protocol.get('rhai5'))==workshop_job and player in seats
            and 0 < start < end <= protocol['turn'] and end-start <= 25, 'Expected a short matched Lite replay')
    receipt = load(source/f'building-replay-saves/receipt-{start}.json')
    # Keep the save path distinct from the harvest archiver imported after
    # the control. Both variants copy this exact same file into the game.
    saved_game = source/'building-replay-saves'/Path(receipt['archive']).name
    require(receipt['turn']==start and receipt['status']=='archived' and sha(saved_game)==receipt['sha256']
            and receipt['native_owner']==load(source/'session-owner.json')
            and receipt['opening_sha256']==protocol['shared_save'], 'Source save identity changed')
    # A passive survey can precede a matched intervention. Replay the
    # exact policy that produced the saved game when checking if a second
    # district could use the threatened footprint later in the same city.
    releases=(control,) if candidate is None else (control,candidate)
    packages = [load(p/'identity.json')['files'] for p in releases]
    require(not standalone_job or not (workshop_job or wonder or protocol.get('rhai5')),
            'Standalone job survey needs a standalone save')
    require(not other_jobs or standalone_job and all(pid in seats for pid,_ in other_jobs),
            'Additional plots must belong to the standalone job survey')
    require(settlement is None or (not any((wonder,workshop_job,standalone_job))
            and start < settlement < end and center is not None),
            'A future city needs a known center and an in-window founding turn')
    if candidate is None:
        require(secondary_district and not (wonder or workshop_job or standalone_job)
                and packages[0]==protocol['lite_release'], 'Passive survey requires the original policy')
    else:
        require(packages[0].keys()==packages[1].keys() and
                [k for k in packages[0] if packages[0][k]!=packages[1][k]]==[SQL if wonder or standalone_job else LUA],
                'Expected one changed Lite policy file')
    csc = pins['packages']['csc']
    installed = Path(csc['path'])
    binary,user,saves = (Path(pins[k]) for k in ('binary','userdata','saves'))
    require(native_profile(binary)==(pins['executable_sha256'],pins['core_sha256']), 'Game version changed')
    require(load(source/'session-closed.json')['verified'], 'Source session still open')
    case = dict(player=player, city=city, plot=plot, district=district, ordinary=ordinary)
    if secondary_district:
        require(secondary_district!=district and not wonder, 'Need two distinct district types')
        case['secondary']=secondary_district
    survey = '\n'.join(read(HERE/name) for name in ('city_material_cue_sites.lua','observe_supply_district_sites.lua'))
    if wonder:
        case['wonder']=wonder
    if workshop_job or settlement is not None:
        case['followOwners']=True
        if center is not None:
            case['center']=center
        if settlement is not None:
            case['settlement']=settlement
    survey += '\nlocal case='+lua(case)+'\n'
    survey += read(HERE/('lite_supplier_wonder.lua' if wonder else 'lite_supplier_watch.lua'))
    if standalone_job:
        # A second city may be using the same plot as a supplier. Observe
        # the physical input even when the district survey is in another city.
        case['job_plot']=standalone_job
        if other_jobs:
            case['other_jobs']=[list(row) for row in other_jobs]
        watched_players=set()
        for pid,ix in [(player,standalone_job),*other_jobs]:
            survey+=f'\ndo local trackedInput,surveyPlayer,surveyBuilders={int(ix)},{int(pid)},{lua(pid not in watched_players)}\n'
            survey+=read(HERE/'lite_input_state.lua')+'\nend\n'
            watched_players.add(pid)
    family='job-deposit' if workshop_job else 'retention' if wonder else 'supplier'
    if settlement is not None:
        family='settlement'
    pair = source/f'{family}-{plot}-{start}-{end}'
    if standalone_job:
        pair = source/f'job-{standalone_job}-{start}-{end}'
    for variant,(pin,expected) in enumerate(zip(releases,packages)):
        out = pair/pin.name
        inputs = dict(case=case, save=receipt['sha256'], start=start, end=end, policy=expected)
        if settlement is not None and (out/'session-closed.json').is_file() and not (out/'result.json').exists():
            write_json(out/'result.json',settlement_result(out,inputs,seats))
        if (out/'result.json').is_file():
            require(load(out/'result.json')['inputs']==inputs and load(out/'session-closed.json')['verified']
                    and load(out/'preferences-restored.json')['verified'], 'Prior replay inputs or restoration differ')
            check_policy(read(out/'Lua.log'))
            continue
        require(not native_inventory() and all(sha(installed/k)==v for k,v in load(qualification).items()),
                'Controller in use or base package changed')
        out.mkdir(parents=True)
        release = LiteRelease(installed/MANIFEST,out,pin)
        require(release.identity==expected, 'Staged release differs')
        c = make_probe_controller(out,user_root=user)
        c.study_endpoint=end
        c.observer_warning_senders=seats
        c.allow_observer_warning_dismissal=c.allow_observer_first_meet_dismissal=True
        c.allow_observer_congress_review=c.allow_one_more_turn=True
        session = ReplaySession(out,c,inventory=native_inventory,hold=HeldProcess,write=write_json)
        slot = saves/f'CSC_LiteSupplier_{start}_{receipt["sha256"][:12]}.Civ6Save'
        created = not slot.exists()
        if created:
            shutil.copyfile(saved_game,slot)
        try:
            require(sha(slot)==receipt['sha256'],'Native save slot differs')
            release.install()
            session.start(lambda:launch(SimpleNamespace(binary=binary),out))
            session.wait_context('MainMenu',600)
            select_stack(session,out,[pins['packages'][key]['id'] for key in enabled],
                         **rhai5_stack_options(pins,enabled))
            session.load_once(slot,sha256=receipt['sha256'],native_directory=saves,turn=start,
                              contexts=('GameCore_Tuner','PlotInfo','CSC_AI_Lite'),
                              eligibility=lambda:sha(slot)==receipt['sha256'],timeout=600)
            verify_modules(session,None,out,pins['core_sha256'])
            with closing(sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
                release.verify(db,workshop_job,read(user/'Logs/Lua.log'))
                if standalone_job:
                    edges=db.execute("""SELECT i.ImprovementType, a.ID, a.AdjacentDistrict,
                        a.YieldType, a.YieldChange, a.PrereqCivic FROM Improvement_Adjacencies i
                        JOIN Adjacency_YieldChanges a ON a.ID=i.YieldChangeId
                        WHERE a.ID GLOB 'CSC_AI_*' ORDER BY a.ID""").fetchall()
                    require(edges,'No Lite improvement edges loaded')
                    write_json(out/'job-edges.json',edges)
                    prices=db.execute("""SELECT ResourceType, YieldChange FROM Resource_YieldChanges
                        WHERE YieldType='YIELD_CSC_AI_PLACEMENT' ORDER BY ResourceType""").fetchall()
                    write_json(out/'deposit-prices.json',prices)
                    preference=db.execute("""SELECT Value FROM AiFavoredItems
                        WHERE ListType='CSC_AI_WANT_UNIT_BUILDER' AND Item='UNIT_BUILDER'""").fetchall()
                    write_json(out/'builder-preference.json',preference)
                if workshop_job:
                    from lite_supplier_job import verify_strategy
                    write_json(out/'supplier-strategies.json',verify_strategy(db))
                if wonder:
                    from lite_supplier_retention import verify_edges
                    write_json(out/'retention-edges.json',verify_edges(db,bool(variant)))
            observers(c,seats)
            if audit_queue:
                from lite_queue_audit import observe
                observe(c,seats,out)
            reply=c.cmd(survey,'PlotInfo','survey-supplier-site')
            # At T100 no major reported the expected city name. Preserve
            # its real Rice tile now and require the city after this turn.
            ready = 'CSC_SUPPLY_REPLAY_CITY' in reply and 'CSC_SUPPLY_REPLAY_DONE' in reply
            pending = ((workshop_job or settlement is not None) and 'CSC_SUPPLY_REPLAY_PENDING' in reply
                       and 'CSC_SUPPLY_REPLAY_STATE' in reply)
            require(ready or pending, 'Could not survey the recorded city or supplier')
            if secondary_district and not pending:
                require('CSC_SECONDARY_CITY' in reply and 'CSC_SECONDARY_DONE' in reply,
                        'Missing second district survey')
            c.play_replay(end)
        finally:
            try:
                if session.owner is not None and session.owner.poll() is None:
                    session.close(restore_preferences=lambda:restore_preferences(c,out) if
                                  (out/'original-preferences.json').is_file() else None,menu_timeout=600)
            finally:
                if not native_inventory():
                    release.restore()
                    if created and slot.is_file() and sha(slot)==receipt['sha256']:
                        slot.unlink()
                    for name in ('Lua.log','AI_CityBuild.csv','City_BuildQueue.csv'):
                        if (user/'Logs'/name).is_file():
                            shutil.copy2(user/'Logs'/name,out/name)
        if settlement is not None:
            write_json(out/'result.json',settlement_result(out,inputs,seats))
            continue
        log=read(out/'Lua.log')
        if workshop_job or standalone_job:
            # Keep competing Builder choices as well as a harvest. If the
            # treatment prevents clearing there is no Clear Plot row to join.
            from ai_lite_harvest_records import archive, archive_reservations
            archive(out,user/'Logs',set(seats))
            width=load(source/'source.json')['map_signature'][0]
            jobs={(player,standalone_job or plot),*other_jobs}
            archive_reservations(out/'supplier-reservations.csv',user/'Logs/AI_Behavior_Trees.csv',
                                 jobs,width,competition=(out/'builder-competition.csv.gz',{pid for pid,_ in jobs}))
            if workshop_job:
                require('RH_DistrictPlanner.lua OK - loaded' in log and 'CSC_TEST_SUPPLIER_JOB_READY' in log,
                        'Check Workshop and Lite initialization and runtime errors')
            else:
                require('CSC_LITE_STANDALONE_START' in log and 'CSC_TEST_INPUT_STATE\t' in log,
                        'Check standalone Lite and input observer')
        check_policy(log)
        # A sample of the city survives foundation even when the supplier
        # footprint is no longer legal. Separately require full Service data.
        observed={int(t) for t in re.findall(r'CSC_SUPPLY_REPLAY_CITY\s+(\d+)',log)}
        counts=services([(out/'Lua.log',start+1,end)],set(seats))
        require(set(range(start+int(workshop_job),end))<=observed and set(range(start+1,end+1))==set(counts['observed_turns']),
                'Incomplete site or Service observations')
        result=dict(inputs=inputs,services=counts,district=district_outcome(log,start,end))
        if workshop_job:
            history=result['district']['supplier_history']
            # Ownership transfers during T101. TurnBegin can sample the
            # outgoing owner before the game's ownership-change event.
            require(set(range(start+2,end)) <= {r['turn'] for r in history if r['player']==player},
                    'The anticipated owner did not hold the recorded city after transfer')
        if wonder:
            from lite_supplier_retention import decisions
            result['wonder']=decisions(out,case,start,end)
        write_json(out/'result.json',result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('source','qualification','control','candidate'):
        parser.add_argument(key,type=Path)
    for key in ('start','end','player','plot'):
        parser.add_argument('--'+key,type=int,required=True)
    for key in ('city','district','ordinary'):
        parser.add_argument('--'+key,required=True)
    parser.add_argument('--audit-queue',action='store_true',help='Read progress in both Lua contexts before autoplay')
    parser.add_argument('--standalone-job',type=int,help='Track a supply plot across two standalone SQL variants')
    compare(**vars(parser.parse_args()))
