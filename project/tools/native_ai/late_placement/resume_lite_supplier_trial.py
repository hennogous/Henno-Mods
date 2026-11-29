"""Finish an interrupted AI Lite supplier experiment from its verified autosave."""
import argparse
from collections import Counter
from pathlib import Path
import shutil
import time
from types import SimpleNamespace

from lightweight_guidance import (HeldProcess, NativeSession, SaveFileUnavailable, SavePermissionUnavailable,
    keep_endpoint_autosave, launch, load, make_probe_controller, native_inventory, observers, replace,
    require, restore_preferences, save_inactive_boundary, select_stack, sha, verify_modules, write_json)


def services(segments, seats):
    links, observed = set(), set()
    for path, first, last in segments:
        # A LINK comes before the census END. A crash can leave a partial
        # census on disk, while a load can repeat the last completed turn.
        # Only use complete observations from the segment assigned that turn.
        segment_links, complete = set(), set()
        with path.open(encoding='utf-8-sig',errors='replace') as stream:
            for line in stream:
                if 'CSC_MILESTONE_SERVICE_LINK\t' in line:
                    t,pid,_,_,building,producer,buyer=line.split('CSC_MILESTONE_SERVICE_LINK\t',1)[1].split()
                    if first<=int(t)<=last and int(pid) in seats:
                        segment_links.add((int(t),pid,building,producer,buyer))
                elif 'CSC_MILESTONE_SERVICE_END\t' in line:
                    t,_,unreadable=line.split('CSC_MILESTONE_SERVICE_END\t',1)[1].split()
                    if first<=int(t)<=last and int(unreadable)==0:
                        complete.add(int(t))
        links.update(row for row in segment_links if row[0] in complete)
        observed.update(complete)
    return dict(by_type=dict(Counter(row[2] for row in links)),total=len(links),
                observed_turns=sorted(observed))


def resume(root,seed,label,turn,checkpoint_hash,out_name):
    pins=load(root/'study.json')['pins']
    arm=root/str(seed)/label
    protocol=load(arm/'protocol.json')
    prefix=arm/f'interrupted-turn-{turn}'
    checkpoint=prefix/f'turn-{turn}.Civ6Save'
    out=arm/out_name
    require(not out.exists() and not native_inventory() and sha(checkpoint)==checkpoint_hash,
            'Recovery needs an unused output, a free game and the preserved save')
    require(protocol['selective_jobs'] and protocol['turn']==200 and protocol['material_hosts_sha256'] is None,
            'Unexpected treatment package')
    package=Path(pins['packages']['csc']['path'])
    normal=load(root/'qualification-package.json')
    staged={}
    for rel,name,field in [('Data/CSC_Q_ALL_AI_Connectors.sql','vocabulary-connectors.sql','active_sha256'),
                           ('Lua_UI/AI/CSC_AI_BakersGameplay.lua','local-gameplay.lua','gameplay_sha256')]:
        dest=package/rel
        require(sha(dest)==normal[rel] and sha(arm/name)==protocol[field],'Package inputs changed')
        staged[dest]=(dest.read_bytes(),(arm/name).read_bytes())
    out.mkdir()
    saves=Path(pins['saves'])
    start=saves/f'CSC_Lite_Supplier_{seed}_T{turn}_{checkpoint_hash[:10]}.Civ6Save'
    if not start.exists():shutil.copy2(checkpoint,start)
    require(sha(start)==checkpoint_hash,'The Load Game entry differs from the archive')
    user=Path(pins['userdata'])
    seats=load(arm/'source.json')['original_ai']
    c=make_probe_controller(out,user_root=user)
    c.study_endpoint=200
    c.observer_warning_senders=seats
    c.allow_observer_warning_dismissal=c.allow_observer_first_meet_dismissal=True
    c.allow_observer_congress_review=c.allow_one_more_turn=True
    session=NativeSession(out,c,inventory=native_inventory,hold=HeldProcess,write=write_json)
    # Restore the original player's subscriptions in the menu before selecting
    # the benchmark stack again. The normal close restores that same snapshot.
    shutil.copy2(arm/'original-preferences.json',out/'original-preferences.json')
    try:
        for path,(_,candidate) in staged.items():replace(path,candidate)
        session.start(lambda:launch(SimpleNamespace(binary=Path(pins['binary'])),out))
        session.wait_context('MainMenu')
        restore_preferences(c,out)
        select_stack(session,out,[pins['packages']['csc']['id']])
        def eligible():
            raw=c.cmd("""assert(GameInfo.Yields.YIELD_CSC_AI_PLACEMENT and CSC_AI_EconomyAdapters==nil)
                local count=0
                for r in GameInfo.Adjacency_YieldChanges() do
                    if r.ID:find('CSC_AI_SUPPLY_JOB_',1,true)==1 and r.YieldChange==6 then count=count+1 end
                end
                assert(count==3)
                print('CSC_SUPPLIER_RECOVERY_OK')""",'CSC_AI_BakersGameplay','verify-supplier-treatment')
            return 'CSC_SUPPLIER_RECOVERY_OK' in raw
        session.issue_load_once(start,sha256=checkpoint_hash,native_directory=saves,turn=turn)
        for context in ('GameCore_Tuner','PlotInfo','CSC_AI_BakersGameplay'):
            session.wait_context(context)
        state=c.state_read('verify-preserved-supplier-turn')
        require(turn<=state['turn']<=turn+1 and eligible(),'Unexpected supplier save or active treatment')
        verify_modules(session,None,out,pins['core_sha256'])
        observers(c,seats)
        # A mid-autoplay autosave may reload with player zero still under
        # native AI control even though the autoplay counter is inactive.
        # Observe that simulation as it runs. Only a verified human handoff
        # enters the controller's ordinary finite-play path.
        deadline=time.monotonic()+600
        while state['turn']<200 and time.monotonic()<deadline:
            if session.owner.poll() is not None:raise RuntimeError('Recovery game exited')
            if not state['active'] and state['player0_human'] and state['local_player']==0:
                c.last_interval_turn=state['turn']
                c.play(min(5*(state['turn']//5+1),200))
            else:
                time.sleep(1)
            state=c.state_read('observe-supplier-continuation')
        require(state['turn']>=200,'Native supplier continuation stopped advancing')
        if state['turn']==200 and state['player0_human'] and not state['active']:
            try:
                saved=save_inactive_boundary(c,turn=200,name=f'CSC_Lite_Supplier_{seed}_T200',
                                            native_directory=saves,archive=out/'endpoint.Civ6Save')
                write_json(out/'checkpoint.json',saved)
            except (SaveFileUnavailable,SavePermissionUnavailable) as exc:
                keep_endpoint_autosave(out,saves,200,str(exc))
        else:
            # Allow the native first-player save and the UI census to settle.
            # The outcome reader clips all later activity at turn 200.
            path=saves/'auto/AutoSave_0200.Civ6Save'
            launched=load(out/'launch-bootstrap.json')['time']
            while time.monotonic()<deadline:
                if path.is_file() and path.stat().st_mtime>=launched and state['turn']>200:break
                time.sleep(1)
                state=c.state_read('await-turn-200-save')
            keep_endpoint_autosave(out,saves,200,'Restored all-AI simulation reached the endpoint')
    finally:
        try:
            if session.owner is not None and session.owner.poll() is None:
                session.close(restore_preferences=lambda:restore_preferences(c,out),menu_timeout=600)
        finally:
            if not native_inventory():
                for path,(original,candidate) in staged.items():
                    require(path.read_bytes() in (candidate,original),'Concurrent package edit')
                    replace(path,original)
    for name in ('Lua.log','AI_CityBuild.csv','City_BuildQueue.csv','AI_Behavior_Trees.csv','UnitOperations.log'):
        shutil.copy2(user/'Logs'/name,out/name)
    # Do not double count the reload turn. The first segment followed the
    # original opening; the second follows an ordinary native save load.
    # Keep its separate chronology and withhold uninterrupted timing credit.
    result=services([(prefix/'Lua.log',1,turn),(out/'Lua.log',turn+1,200)],set(seats))
    result.update(seed=seed,resumed_from=turn,checkpoint_sha256=checkpoint_hash,
                  endpoint_folder=str(out),uninterrupted_timing=False)
    write_json(root/(label+'-results.json'),result)
    print('Resumed supplier experiment',result['total'],'Service turns;',len(result['observed_turns']),'turns observed.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('seed',type=int)
    p.add_argument('label')
    p.add_argument('turn',type=int)
    p.add_argument('checkpoint_hash')
    p.add_argument('out_name')
    resume(**vars(p.parse_args()))
