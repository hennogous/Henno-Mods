"""Observe standalone Lite from a pinned save. An explicit short customer
trial can vary a single private buyer forecast in the replay only."""
from pathlib import Path
import shutil
import sqlite3
from contextlib import closing
from types import SimpleNamespace

from driver import (HERE, HeldProcess, launch, load, lua, make_probe_controller, native_inventory,
                    read, require, restore_preferences, sha, write_json)
from economy_factorial import development_package_files, native_profile, rhai5_stack_options, select_stack
from lightweight_guidance import observers, verify_modules
from lite_release import LiteRelease
from lite_research_pool import channels
from lite_supplier_choice import check_policy
from rhai5_delivery import MANIFEST, SQL
from rhai5_saved_building_replay import ReplaySession


def site_surveys(requests,seats):
    """Build read-only watches for several decisions from the same opening.

    The player and city ID form a pair. Several empires can have a city
    with the same internal ID. Keep each Lua observer's locals separate.
    """
    result = {}
    for pid,cid,plot,kind in requests:
        require(all(type(i) is int and i>=0 for i in (pid,cid,plot)) and pid in seats
                and isinstance(kind,str) and kind.startswith('DISTRICT_')
                and kind.isascii() and kind.replace('_','').isalnum(), 'Invalid survey')
        key = pid,cid,kind
        require(key not in result, 'One footprint comparison per city and district')
        result[key] = f"local pid,cid,plot,kind,detailed={pid},{cid},{plot},'{kind}',true\n"
    return result


def wonder_observer(player, supplier, watch_wonder):
    """Reuse the site census without changing the earlier SQL experiment."""
    city,building=watch_wonder
    require(type(supplier) is int and supplier>=0
            and all(isinstance(s,str) and s.startswith(prefix) and s.isascii()
                    and s.replace('_','').isalnum()
                    for s,prefix in ((city,'LOC_CITY_NAME_'),(building,'BUILDING_'))),
            'Expected an input plot, city name key and Wonder')
    case=dict(player=player,plot=supplier,city=city,wonder=building)
    return '\n'.join([read(HERE/'city_material_cue_sites.lua'),read(HERE/'observe_supply_district_sites.lua'),
                      'local case='+lua(case),read(HERE/'lite_supplier_wonder.lua')])


def replay(source, study, pin, start, end, player, label, customer=None, forecast=None, supplier=None,
           recover_from=None, surveys=(), timed=False, watch_buyer=None, other_inputs=(), watch_wonder=None,
           plot_items=(), farm_trial=False):
    """The first launch freezes the restored package for subsequent matched arms."""
    pins=load(source.parent.parent/'study.json')['pins']
    protocol=load(source/'protocol.json')
    require(not farm_trial or (supplier is not None and not timed),
            'Use the Farm price trial only for an untimed supplier replay')
    seats=load(source/'source.json')['original_ai']
    watches=site_surveys(surveys,seats)
    wonder=wonder_observer(player,supplier,watch_wonder) if watch_wonder is not None else None
    require(not other_inputs or (supplier is not None and
            all(type(plot) is int and plot>=0 and plot!=supplier for plot in other_inputs)),
            'Additional supply plots require a different primary supplier')
    if watch_buyer is not None:
        require(customer and not forecast and isinstance(watch_buyer,str) and watch_buyer.isascii()
                and watch_buyer.startswith('BUILDING_') and watch_buyer.replace('_','').isalnum(),
                'Use the passive building preview independently of a forecast override')
    require(not watches or not (customer or forecast),'Use batch surveys independently of customer trials')
    installed=Path(pins['packages']['csc']['path'])
    binary,user,saves=(Path(pins[k]) for k in ('binary','userdata','saves'))
    require(0<start<end<=protocol['turn'] and not protocol.get('rhai5') and player in seats,
            'Use a standalone game and an original AI seat')
    require(native_profile(binary)==(pins['executable_sha256'],pins['core_sha256']), 'Game version changed')
    require(not native_inventory() and not (study/'PAUSE').exists(), 'Check game controller')
    require(shutil.disk_usage(study).free>10*1024**3, 'Check storage')
    receipt=load(source/f'building-replay-saves/receipt-{start}.json')
    save=source/'building-replay-saves'/Path(receipt['archive']).name
    require(receipt['status']=='archived' and receipt['turn']==start and sha(save)==receipt['sha256']
            and receipt['native_owner']==load(source/'session-owner.json')
            and receipt['opening_sha256']==protocol['shared_save'], 'Checkpoint mismatch')
    package=development_package_files(installed)
    identity=study/'base.json'
    if not identity.exists():
        # Tooltips and localization can have changed since the full game.
        # Require the same gameplay and manifest, then pin every current file.
        original=pins['packages']['csc']['files']
        changed=[k for k in set(original)|set(package) if package.get(k)!=original.get(k)]
        require(all(k.startswith(('Lua_UI\\Lenses\\','Lua_UI\\Pedia\\','Text\\'))
                    or Path(k).name in ('ToolTipLoader_CSCQuarterCustomers.lua','CSC_ServicePresentation.lua',
                                       'CSC_WonderServicePlotTooltip_Base.lua','CSC_WonderServicePlotTooltip_Suk.lua')
                    for k in changed), 'Unreviewed deployment changes: '+str(changed))
        write_json(identity,package)
    require(package==load(identity), 'Installed package changed between arms')
    out=study/label
    out.mkdir()
    release=LiteRelease(installed/MANIFEST,out,pin)
    write_json(out/'inputs.json',dict(save=receipt['sha256'],start=start,end=end,player=player,
                                     release=release.identity,source=str(source)))
    c=make_probe_controller(out,user_root=user)
    c.study_endpoint=end
    c.observer_warning_senders=seats
    c.allow_observer_warning_dismissal=c.allow_observer_first_meet_dismissal=True
    c.allow_observer_congress_review=c.allow_one_more_turn=True
    session=ReplaySession(out,c,inventory=native_inventory,hold=HeldProcess,write=write_json)
    slot=saves/f'CSC_LiteResearch_{start}_{receipt["sha256"][:12]}.Civ6Save'
    created=not slot.exists()
    if created:
        shutil.copyfile(save,slot)
    try:
        require(sha(slot)==receipt['sha256'],'Native save slot differs')
        release.install()
        session.start(lambda:launch(SimpleNamespace(binary=binary),out))
        session.wait_context('MainMenu',600)
        if recover_from is not None:
            # A host shutdown can leave the prior probe's narrow mod set
            # active. Restore the user's exact stack before the next game
            # captures what it will restore on its own clean exit.
            require(recover_from.parent==study and not (recover_from/'preferences-restored.json').exists()
                    and load(recover_from/'inputs.json')['save']==receipt['sha256'],
                    'Recovery must be for the same interrupted checkpoint')
            restore_preferences(c,recover_from)
        select_stack(session,out,[pins['packages']['csc']['id']],**rhai5_stack_options(pins,['csc']))
        session.load_once(slot,sha256=receipt['sha256'],native_directory=saves,turn=start,
                          contexts=('GameCore_Tuner','PlotInfo','CSC_AI_Lite'),
                          eligibility=lambda:sha(slot)==receipt['sha256'],timeout=600)
        verify_modules(session,None,out,pins['core_sha256'])
        with closing(sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
            release.verify(db,False,read(user/'Logs/Lua.log'))
            if timed:
                from lite_review_clock import rule_counts
                write_json(out/'rule-counts.json',rule_counts(db))
            if timed=='yield-count':
                from lite_review_clock import verify_extra_yields
                write_json(out/'yield-count.json',verify_extra_yields(db))
            has_jobs=db.execute("SELECT 1 FROM sqlite_master WHERE name='CSC_AI_RecoverJobs'").fetchone()
            require(has_jobs or not farm_trial,'Farm trial requires recovery jobs')
            if has_jobs:
                # Experimental strategies can exist in the gameplay file
                # even if a later statement failed. Verify both weights.
                signals=db.execute("""SELECT j.Host,j.Job,j.Signal,j.Strategy,a.YieldChange,d.Value,b.Value
                    FROM CSC_AI_RecoverJobs j JOIN Adjacency_YieldChanges a
                        ON a.ID='CSC_EXTRA_' || j.Origin AND a.YieldType=j.Signal AND a.AdjacentDistrict=j.Host
                    JOIN AiFavoredItems d ON d.ListType='DefaultYieldBias' AND d.Item=j.Signal
                    JOIN AiFavoredItems b ON b.ListType=j.Bias AND b.Item=j.Signal
                    JOIN Strategy_Priorities s ON s.StrategyType=j.Strategy AND s.ListType=j.Bias
                    ORDER BY j.Strategy,j.Host""").fetchall()
                write_json(out/'repair-signals.json',signals)
                from lite_shared_supply_trial import verify_weights
                verify_weights(signals,db.execute("SELECT COUNT(*) FROM CSC_AI_RecoverJobs").fetchone()[0],
                               farm_trial)
                if b'CSC_TEST_DISPLACE_' in release.payload[SQL]:
                    from lite_shared_supply_trial import replacement_rows
                    penalties=replacement_rows(db)
                    require(penalties and len({r[1] for r in penalties})==1
                            and {r[0] for r in penalties}=={r[0] for r in signals if r[1]=='IMPROVEMENT_FARM'},
                            'Check the replay-only competing job prices')
                    write_json(out/'replacement-weights.json',penalties)
                if timed=='pooled-jobs':
                    jobs={r[1] for r in signals}
                    types={r[2] for r in signals}
                    require(len(jobs)==len(types)==len({r[3] for r in signals})<len(signals)
                            and len({(r[1],r[2],r[3]) for r in signals})==len(jobs),
                            'Expected one active recovery catalogue entry per improvement')
                    write_json(out/'yield-count.json',dict(edges=len(signals),jobs=len(jobs),
                               total=db.execute('SELECT COUNT(*) FROM Yields').fetchone()[0]))
            if db.execute("SELECT 1 FROM sqlite_master WHERE name='CSC_AI_ServiceResearch'").fetchone():
                links=db.execute("""SELECT Service,Producer,Customer,Topic,BaseCount,SpecCount
                    FROM CSC_AI_ServiceResearch ORDER BY 1,2,3,4""").fetchall()
                write_json(out/'service-research.json',links)
                require(links and db.execute("""SELECT COUNT(*) FROM Strategy_Priorities
                    WHERE StrategyType GLOB 'CSC_AI_UNLOCK_*'""").fetchone()[0]==2*len({r[3] for r in links}),
                    'Incomplete research priorities')
                if b'CREATE TEMP TABLE CSC_ResearchPairs' in release.payload[SQL]:
                    # The reader is imported alongside the replay controller.
                    # A queued process can outlive an edit to the underlying
                    # strategy log format. Resolve that dependency before
                    # starting Civ, while both readers are on the same revision.
                    write_json(out/'research-signals.json',channels(db))
            write_json(out/'research-lists.json',db.execute("""SELECT a.ListType,l.System,l.LeaderType,a.Item,a.Favored,a.Value
                FROM AiFavoredItems a JOIN AiLists l USING(ListType)
                WHERE l.System IN ('Civics','Technologies') ORDER BY a.ListType,a.Item""").fetchall())
        observers(c,seats)
        if plot_items:
            from lite_plot_log import indices
            indices(c,out,plot_items)
        raw=c.cmd('local observedPlayer='+str(player)+'\n'+read(HERE/'lite_service_unlock_watch.lua'),
                  'PlotInfo','watch-service-research')
        require('CSC_UNLOCK_WATCH_READY' in raw,'Research observer unavailable')
        if wonder:
            response=c.cmd(wonder,'PlotInfo','watch-wonder-alternatives')
            require('CSC_SUPPLY_REPLAY_CITY' in response and 'CSC_SUPPLY_REPLAY_DONE' in response,
                    'Wonder survey did not reach the city')
            write_json(out/'wonder.json',dict(player=player,plot=supplier,city=watch_wonder[0],wonder=watch_wonder[1]))
        if supplier is not None:
            require(isinstance(supplier,int) and supplier>=0,'Invalid supplier index')
            setup=f'local trackedInput,surveyPlayer,surveyBuilders={supplier},{player},true\n'
            raw=c.cmd(setup+read(HERE/'lite_input_state.lua'),'PlotInfo','watch-supplier-recovery')
            # Use the same gameplay objects as the normal district census.
            # The UI context supplies unit positions but its indexed
            # districts do not expose the same location methods.
            partners=c.cmd(setup+read(HERE/'lite_input_partners.lua'),'CSC_AI_BakersGameplay',
                           'watch-supplier-partners')
            require('CSC_TEST_INPUT_STATE' in raw and 'CSC_TEST_PARTNERS_END' in partners,
                    'Supplier or partner observer unavailable')
            for other in sorted(set(other_inputs)):
                # The primary plot already records this player's Builder
                # inventory. Keep the extra watches to physical tile state.
                setup=f'local trackedInput,surveyPlayer,surveyBuilders={other},{player},false\n'
                raw=c.cmd(setup+read(HERE/'lite_input_state.lua'),'PlotInfo',f'watch-input-{other}')
                require('CSC_TEST_INPUT_STATE' in raw,'Additional input observer unavailable')
            write_json(out/'supplier.json',dict(plot=supplier,player=player,
                       **({'other_inputs':sorted(set(other_inputs))} if other_inputs else {})))
        if customer:
            city, plot, district = customer
            require(isinstance(city,int) and isinstance(plot,int) and district.startswith('DISTRICT_')
                    and district.replace('_','').isalnum(), 'Invalid district observation')
            write_json(out/'customer.json',dict(city=city,plot=plot,district=district,player=player))
            setup=f"local pid,cid,plot,kind,detailed={player},{city},{plot},'{district}',false\n"
            if watch_buyer:
                # Read the real forecast from the running policy. No trial
                # modifier or forced preview is installed by this observer.
                setup+=f"local buyer='{watch_buyer}'\n"
                write_json(out/'buyer-observer.json',dict(building=watch_buyer))
            if forecast:
                # Short paired mechanism test only. Use the same frozen SQL,
                # placement logic and observer in both arms. Never change orders.
                buyer, enabled = forecast
                require(buyer.startswith('BUILDING_') and buyer.replace('_','').isalnum()
                        and isinstance(enabled,bool) and end-start<=15,'Invalid buyer forecast trial')
                setup+=f"local buyer,enabled='{buyer}',{str(enabled).lower()}\n"
                write_json(out/'trial.json',dict(buyer=buyer,enabled=enabled))
                raw=c.cmd(setup+read(HERE/'lite_customer_forecast_trial.lua'),
                          'GameCore_Tuner','test-future-customer')
                require('CSC_BUYER_TRIAL_READY' in raw,'Unqualified customer trial')
            raw=c.cmd(setup+read(HERE/'lite_customer_investment_watch.lua'),
                      'PlotInfo','watch-customer-investment')
            require('CSC_CUSTOMER_WINDOW_READY' in raw,'Customer observer unavailable')
            raw=c.cmd(setup+read(HERE/'lite_customer_site_alternatives.lua'),
                      'GameCore_Tuner','watch-customer-alternatives')
            require('CSC_ALTERNATIVES_READY' in raw,'Customer site comparison unavailable')
        if watches:
            write_json(out/'site-surveys.json',surveys)
            for (p,city,kind),setup in watches.items():
                raw=c.cmd(setup+read(HERE/'lite_customer_investment_watch.lua'),
                          'PlotInfo',f'window-{p}-{city}-{kind}')
                require('CSC_CUSTOMER_WINDOW_READY' in raw,'Site window unavailable')
                raw=c.cmd(setup+read(HERE/'lite_customer_site_alternatives.lua'),
                          'GameCore_Tuner',f'rivals-{p}-{city}-{kind}')
                require('CSC_ALTERNATIVES_READY' in raw,'Site comparison unavailable')
        if timed:
            import lite_review_clock
            lite_review_clock.install(c)
            if timed=='dormant':
                write_json(out/'dormant-trial.json',lite_review_clock.dormant_trial(c,seats,start))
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
                for name in ('Lua.log','AI_CityBuild.csv','City_BuildQueue.csv','AI_Research.csv',
                             'AI_Victories.csv','AI_Planning.csv','AI_GovtPolicies.csv',
                             'AI_Strategies.csv','Database.log'):
                    if (user/'Logs'/name).is_file():
                        shutil.copy2(user/'Logs'/name,out/name)
                if supplier is not None and (user/'Logs/AI_Behavior_Trees.csv').exists():
                    # Preserve the selected reservation and competitors before
                    # the next game rotates the much larger behavior tree log.
                    from ai_lite_harvest_records import archive_reservations
                    width=load(source/'source.json')['map_signature'][0]
                    archive_reservations(out/'supplier-reservations.csv',user/'Logs/AI_Behavior_Trees.csv',
                                         {(player,plot) for plot in (supplier,*other_inputs)},width,
                                         competition=(out/'builder-competition.csv.gz',{player}))
    log=read(out/'Lua.log')
    if supplier is not None:
        from lite_shared_supply_trial import input_receipts
        write_json(out/'input-events.json',input_receipts(log,player,[supplier,*other_inputs]))
    if wonder:
        from lite_supplier_retention import decisions
        import re
        seen={int(t) for t in re.findall(r'CSC_SUPPLY_REPLAY_CITY\s+(\d+)',log)}
        require(set(range(start,end))<=seen,'Missing Wonder survey turns')
        write_json(out/'wonder-sites.json',decisions(out,load(out/'wonder.json'),start,end))
    if watches:
        require('CSC_CUSTOMER_WINDOW_FAULT' not in log and 'CSC_ALTERNATIVES_FAULT' not in log,
                'Site observer fault')
        windows=set()
        rivals=set()
        for line in log.splitlines():
            if 'CSC_CUSTOMER_WINDOW\t' in line:
                windows.add(tuple(line.split('\t')[2:6]))
            if 'CSC_CUSTOMER_ALTERNATIVE\t' in line:
                rivals.add(tuple(line.split('\t')[2:5]))
        for p,city,plot,kind in surveys:
            require((str(p),str(city),str(plot),kind) in windows
                    and (str(p),str(city),kind) in rivals,'Missing city in site surveys')
    if customer:
        require('CSC_CUSTOMER_WINDOW\t' in log and 'CSC_CUSTOMER_WINDOW_FAULT' not in log
                and 'CSC_ALTERNATIVES_FAULT' not in log,
                'Customer observer incomplete')
    if watch_buyer:
        require('CSC_BUYER_PREVIEW\t' in log,'Missing passive buyer forecast')
    if forecast:
        require('CSC_BUYER_PREVIEW\t' in log and 'CSC_BUYER_TRIAL_FAULT' not in log,
                'Missing preview or test failure')
    if timed=='skip':
        lite_review_clock.verify_omission(log,start,end)
    else:
        check_policy(log)
        require('CSC_PASS_SKIPPED' not in log,'Unexpected pass omission')
    require('CSC_MILESTONE_SERVICE_FAULT' not in log and 'CSC_LITE_UNLOCK_FAULT' not in log
            and 'CSC_UNLOCK_PATH' in log,'Incomplete observers or research failure')
    require(development_package_files(installed)==package and load(out/'preferences-restored.json')['verified']
            and load(out/'session-closed.json')['verified'], 'Verify restored settings and mod')
    if timed:
        lite_review_clock.report(out,start,end,skipped=timed=='skip')
    print('Verified and restored',label,flush=True)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Completed game containing building-replay-saves')
    parser.add_argument('study', type=Path, help='Shared output root for the matched replays')
    parser.add_argument('pin', type=Path, help='Existing frozen Lite release directory')
    parser.add_argument('label', help='New arm name')
    parser.add_argument('--player', type=int, required=True)
    parser.add_argument('--start', type=int, required=True)
    parser.add_argument('--end', type=int, required=True)
    parser.add_argument('--customer',nargs=3,metavar=('CITY_ID','PLOT','DISTRICT'))
    parser.add_argument('--supplier',type=int,help='Observe the specified material plot and nearby Builder decisions')
    parser.add_argument('--forecast',nargs=2,metavar=('BUILDING','off|on'),
                        help='Short matched test of a future buyer, requires --customer')
    args = parser.parse_args()
    if args.customer:
        city,plot,district=args.customer
        args.customer=(int(city),int(plot),district)
    if args.forecast:
        buyer,switch=args.forecast
        require(args.customer and switch in ('off','on'),'Specify a customer and off or on')
        args.forecast=(buyer,switch=='on')
    require(args.pin.is_dir() and (args.pin/'identity.json').is_file(), 'Use a pinned release')
    require(Path(args.label).name == args.label and args.label not in ('', '.', '..'), 'Invalid arm name')
    args.study.mkdir(parents=True, exist_ok=True)
    replay(**vars(args))
