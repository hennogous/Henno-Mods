"""Use the real controller overlay to check activation, expiration and data bindings."""
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from lite_supplier_job import LUA, SQL, build, verify_strategy
from lite_supplier_choice import HERE, read, district_outcome
from test_lite_lifecycle import LUA as SCRIPT, SQL as DATABASE


class SupplierJobTests(unittest.TestCase):
    def test_only_a_non_supplier_uses_the_matching_farm_gate(self):
        from lite_shared_supply_trial import replacement_trial, replacement_rows
        golf='IMPROVEMENT_GOLF_COURSE'
        tables=b"""
        CREATE TABLE Improvements(ImprovementType);
        INSERT INTO Improvements VALUES('IMPROVEMENT_GOLF_COURSE');
        CREATE TABLE Improvement_Adjacencies(ImprovementType,YieldChangeId);
        CREATE TABLE Adjacency_YieldChanges(ID PRIMARY KEY, Description, YieldType,
                                            YieldChange, TilesRequired, AdjacentDistrict);
        CREATE TABLE CSC_AI_RecoverJobs(Host,Job,Signal,Bias);
        INSERT INTO CSC_AI_RecoverJobs VALUES ('A','IMPROVEMENT_FARM','F','X'),
            ('B','IMPROVEMENT_FARM','F','Y'), ('B','IMPROVEMENT_GOLF_COURSE','G','Z'),
            ('C','IMPROVEMENT_CAMP','G','Z');
        CREATE TABLE AiFavoredItems(ListType,Item,Value);
        INSERT INTO AiFavoredItems VALUES ('DefaultYieldBias','F',-100),('X','F',125),('Y','F',125);
        """
        payload={SQL:tables,LUA:b'CSC_TEST_KEEP_INPUT'}
        with sqlite3.connect(':memory:') as db:
            db.executescript(replacement_trial(payload,golf)[SQL].decode())
            self.assertEqual(replacement_rows(db),[('A',golf,'F',-36)])
            db.execute("DELETE FROM AiFavoredItems WHERE ListType='X'")
            self.assertEqual(replacement_rows(db),[])
        with self.assertRaises(RuntimeError):
            replacement_trial(payload,'IMPROVEMENT_FARM')

    def test_farm_ceiling_is_limited_to_the_active_farm_list(self):
        from lite_shared_supply_trial import farm_weight_trial, verify_weights
        tables=b"""
        CREATE TABLE CSC_AI_RecoverJobs AS
            SELECT 'A' Host, 'IMPROVEMENT_FARM' Job, 'F' Signal, 'X' Bias
            UNION ALL SELECT 'B','IMPROVEMENT_FARM','F','Y'
            UNION ALL SELECT 'A','IMPROVEMENT_MINE','M','Z';
        CREATE TABLE AiFavoredItems(ListType,Item,Value);
        INSERT INTO AiFavoredItems VALUES ('DefaultYieldBias','F',-100),
            ('DefaultYieldBias','M',-100),('X','F',125),('Y','F',125),('Z','M',125),
            ('Other','F',125),('X','M',125);
        """
        payload={SQL:tables,LUA:b'CSC_TEST_KEEP_INPUT'}
        with sqlite3.connect(':memory:') as db:
            db.executescript(farm_weight_trial(payload)[SQL].decode())
            rows=db.execute("""SELECT Host,Job,Signal,Bias,4,d.Value,b.Value
                FROM CSC_AI_RecoverJobs j
                JOIN AiFavoredItems d ON d.ListType='DefaultYieldBias' AND d.Item=j.Signal
                JOIN AiFavoredItems b ON b.ListType=j.Bias AND b.Item=j.Signal""").fetchall()
            verify_weights(rows,3,True)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM AiFavoredItems WHERE Value=1000').fetchone()[0],2)
            with self.assertRaises(RuntimeError):
                verify_weights(rows,3,False)
            with self.assertRaises(RuntimeError):
                verify_weights(rows+rows,6,True)
        with self.assertRaises(RuntimeError):
            farm_weight_trial({SQL:tables,LUA:b'ordinary'})

    def test_replacement_scope_excludes_unrelated_reservations_and_counts_repeated_orders(self):
        from lite_replacement_scope import reservations, summary
        prefix='175, 5, City A, Build City Improvement, SUCCESS, '
        job=prefix+'Decode Trigger, Improve: IMPROVEMENT_GOLF_COURSE; Value: 343'
        site=prefix+'Reserve Plot, Reserving plot 17 10'
        for bad in (site.replace('City A','City B'),site.replace('175','176'),
                    site.replace('SUCCESS','READY'),site.replace('17','-1')):
            self.assertEqual(list(reservations([job,bad,site],74)),[])
        self.assertEqual(list(reservations([job,site],74)),[(175,5,'IMPROVEMENT_GOLF_COURSE',757,343)])
        rows=[dict(job='golf',plot=757,near=True,active=True,shared_request=True)]
        rows+=[dict(rows[0],active=False,plot=1),dict(rows[0],near=False,plot=2),rows[0]]
        self.assertEqual(summary(rows)['golf'],dict(reservations=4,near=3,active=2,
                                                     plots=[757],shared_requests=[757]))

    def test_supply_requests_use_active_yields_and_report_native_overlap(self):
        from lite_recovery_history import audit
        a, b = 'CSC_AI_RECOVER_A', 'CSC_AI_RECOVER_B'
        lines = [f'CSC_TEST_KEEP_INPUT\t{t}\t3\t28\t{a}\t{b}' for t in range(1,5)]
        lines.append(f'CSC_RECOVERY_READY\t2\t3\t17\t19\t{b}\tservice\trepair')
        log = [f'1, 3, {a}, Following', f'2, 3, {b}, Following',
               f'3, 3, {a}, Stopped', f'3, 3, {b}, Stopped', f'4, 3, {b}, Following']
        r = audit(lines, log, [3], {a:'farm', b:'farm'}, 4)
        self.assertEqual(r['counts'], dict(recovery=1, recovery_covered=1,
                                           preservation=3, preservation_covered=2))
        self.assertEqual(r['simultaneous'], [dict(player=3,turn=2,signal='farm',strategies=2)])
        self.assertEqual([x['turn'] for x in r['uncovered']], [3])
        self.assertEqual(r['uncovered'][0]['turns_since_stop'], [0,0])

    def test_repair_supersedes_preparation_of_the_same_signal_in_either_order(self):
        from lite_recovery_history import audit
        a, b = 'CSC_AI_RECOVER_A', 'CSC_AI_RECOVER_B'
        lines = [f'CSC_PREPARE_INPUT\t{t}\t3\t28\t30\t{a}\tservice\tbuild' for t in (1,2)]
        lines.append(f'CSC_RECOVERY_READY\t2\t3\t17\t19\t{b}\tservice\trepair')
        for records in (lines,lines[::-1]):
            result = audit(records,[f'2, 3, {b}, Following'],[3],{a:'farm',b:'farm'},2)
            self.assertEqual(result['counts'],dict(preparation=1,recovery=1,recovery_covered=1))
            self.assertEqual(result['uncovered'][0]['category'],'preparation')

    def test_harvest_survives_stale_plotinfo_and_two_affected_producers(self):
        from lite_shared_supply_trial import input_receipts
        log=['CSC_TEST_INPUT_STATE\t199\t940\t1\tRESOURCE_MAIZE\t-\tfalse\t-1\t0',
             'CSC_QUARTER_WATCH_HARVEST\tturn=198\tplayer=1\tplot=940']
        for q in (941,1013):
            log.append('CSC_QUARTER_WATCH_SUPPLIER_LOSS\tplayer=1\tsupplier=940\tturn=199'
                       f'\tquarter={q}\tlastWorking=false\tlastDeposit=true')
        r=input_receipts('\n'.join(log),1,[940])[940]
        self.assertEqual(r,dict(harvest=[198],working_lost=[],ui_absent=[],
                                deposit_lost=[(199,941),(199,1013)]))

    def test_wonder_replay_uses_ordinary_placement_query_on_named_city(self):
        from lite_service_unlock_replay import wonder_observer
        setup=('LOC_CITY_NAME_TENOCHTITLAN','BUILDING_BIG_BEN')
        script=wonder_observer(3,2248,setup)
        LuaRuntime().compile(script)
        for token in (*setup,'2248','p:CanHaveWonder','CSC_RETAIN_WONDER'):
            self.assertIn(token,script)
        self.assertNotIn('SetProperty(',script)
        with self.assertRaises(RuntimeError):
            wonder_observer(3,None,setup)

    def test_deposit_trials_price_each_harvestable_input_once_only_for_standalone(self):
        from lite_job_edges import statement, RESOURCE_TRIALS
        for test,amount in RESOURCE_TRIALS.items():
            with sqlite3.connect(':memory:') as db:
                db.executescript("""
                    CREATE TABLE CSC_AI_LiteProfile(Workshop);
                    INSERT INTO CSC_AI_LiteProfile VALUES(1);
                    CREATE TABLE CSC_AI_LightSupply(ResourceType);
                    INSERT INTO CSC_AI_LightSupply VALUES('shared'),('shared'),('locked'),('prior');
                    CREATE TABLE Resource_Harvests(ResourceType);
                    INSERT INTO Resource_Harvests VALUES('shared'),('shared'),('other'),('prior');
                    CREATE TABLE Resource_YieldChanges(ResourceType,YieldType,YieldChange);
                    INSERT INTO Resource_YieldChanges VALUES('prior','YIELD_CSC_AI_PLACEMENT',2),
                                                           ('shared','YIELD_FOOD',1);
                """)
                db.executescript(statement(test))
                self.assertEqual(db.execute('SELECT count(*) FROM Resource_YieldChanges').fetchone(),(2,))
                db.execute('UPDATE CSC_AI_LiteProfile SET Workshop=0')
                db.executescript(statement(test)*2)
                self.assertEqual(db.execute('SELECT * FROM Resource_YieldChanges ORDER BY 1,2').fetchall(),
                    [('prior','YIELD_CSC_AI_PLACEMENT',2),('shared','YIELD_CSC_AI_PLACEMENT',amount),
                     ('shared','YIELD_FOOD',1)])

    def test_worker_trial_changes_only_the_active_standalone_units_list(self):
        from lite_job_edges import statement
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                CREATE TABLE AiFavoredItems(ListType,Item,Value);
                INSERT INTO CSC_AI_LiteProfile VALUES(1);
                INSERT INTO AiFavoredItems VALUES
                    ('CSC_AI_WANT_UNIT_BUILDER','UNIT_BUILDER',10),
                    ('UnitPriorityBoosts','UNIT_BUILDER',10);
            """)
            for workshop,expected in [(1,10),(0,60)]:
                db.execute('UPDATE CSC_AI_LiteProfile SET Workshop=?',(workshop,))
                db.executescript(statement('worker'))
                self.assertEqual(db.execute('SELECT Value FROM AiFavoredItems ORDER BY ListType').fetchall(),
                                 [(expected,),(10,)])

    def test_record_worker_positions_once_for_two_deposits(self):
        events=[]
        vm=LuaRuntime()
        vm.globals().record=lambda *row:events.append(row)
        survey=read(HERE/'lite_input_state.lua')
        vm.execute("""
            local print=record
            Game={GetCurrentGameTurn=function()return 175 end}
            local p={GetResourceType=function()return 1 end,GetImprovementType=function()return -1 end,
                     GetOwner=function()return 1 end,IsImprovementPillaged=function()return false end,
                     GetDistrictType=function()return -1 end}
            Map={GetPlotByIndex=function()return p end}
            GameInfo={Resources={},Yields={},Improvements={},Units={UNIT_BUILDER={Index=4}}}
            local worker={GetOwner=function()return 1 end,GetType=function()return 4 end,
                          GetID=function()return 19 end,GetX=function()return 20 end,GetY=function()return 9 end,
                          GetBuildCharges=function()return 2 end,GetMovesRemaining=function()return 0 end}
            Units={GetUnitsInPlot=function()return {worker} end}
            Players={{GetUnits=function()return {Members=function()return ipairs({worker}) end} end}}
            Events={TurnBegin={Add=function()end}}
            do local trackedInput,surveyPlayer,surveyBuilders=1172,1,true
        """ + survey + """
            end
            do local trackedInput,surveyPlayer,surveyBuilders=1100,1,false
        """ + survey + """
            end
        """)
        self.assertEqual([r[2] for r in events if r[0]=='CSC_TEST_INPUT_STATE'],[1172,1100])
        self.assertEqual([r[3] for r in events if r[0]=='CSC_TEST_INPUT_OCCUPIED'],['1/19/4']*2)
        self.assertEqual([r[3] for r in events if r[0]=='CSC_TEST_INPUT_BUILDER'],[19])

    def test_partner_observer_tracks_damage_across_city_lines_only_near_input(self):
        events=[]
        vm=LuaRuntime()
        vm.globals().record=lambda *row:events.append(row)
        vm.execute("""
            local print=record
            local trackedInput,surveyPlayer=1,3
            local turn=200
            local function plot(i)
                return {GetIndex=function()return i end,GetX=function()return i end,
                    GetY=function()return 0 end,GetOwner=function()return 3 end,
                    GetDistrictType=function()return i end,GetType=function()return i end,
                    IsComplete=function()return true end,IsPillaged=function()return false end}
            end
            Map={GetPlotByIndex=plot,GetPlot=plot,
                GetAdjacentPlots=function(x)return {plot(x+1)} end}
            Game={GetCurrentGameTurn=function()return turn end}
            GameInfo={Districts={{},{DistrictType="Producer"},{DistrictType="Buyer"}},
                Buildings=function()
                    local read=false
                    return function()
                        if read then return end
                        read=true
                        return {Index=7,BuildingType="Customer"}
                    end
                end}
            local function city(i)
                return {GetID=function()return i*10 end,
                    GetDistricts=function()return {GetNumDistricts=function()return 1 end,
                        GetDistrictByIndex=function()return plot(i) end}end,
                    GetBuildings=function()return {HasBuilding=function()return i~=2 end,
                        GetBuildingLocation=function()return i end,
                        IsPillaged=function()return turn>200 end}end}
            end
            Players={[3]={GetCities=function()return {Members=function()
                return ipairs({city(2),city(3),city(4)}) end}end}}
            GameEvents={OnGameTurnStarted={Add=function(f)turn=201;f()end}}
        """ + read(HERE/'lite_input_partners.lua'))
        self.assertEqual([r[3:5] for r in events if r[0]=='CSC_TEST_PARTNER_DISTRICT'],
                         [(20,2),(30,3)]*2)
        self.assertEqual([(r[1],r[4],r[-1]) for r in events if r[0]=='CSC_TEST_PARTNER_BUILDING'],
                         [(200,3,'false'),(201,3,'true')])

    def test_solar_observer_follows_alternatives_through_clearing_and_unlock(self):
        events=[]
        vm=LuaRuntime()
        vm.globals().record=lambda *row:events.append(row)
        vm.execute("""
            local print=record
            local trackedInput,surveyPlayer=1,3
            local turn=175
            local function tile(i)
                return {GetIndex=function()return i end,GetX=function()return i end,
                    GetY=function()return 0 end,GetOwner=function()return i==3 and turn>=177 and 2 or 3 end,
                    GetTerrainType=function()return 4 end,GetFeatureType=function()return -1 end,
                    GetResourceType=function()return i==1 and turn<177 and 13 or -1 end,
                    GetImprovementType=function()return i==1 and turn<177 and 9 or -1 end,
                    GetDistrictType=function()return -1 end}
            end
            Game={GetCurrentGameTurn=function()return turn end}
            GameInfo={Improvements={IMPROVEMENT_FARM={Index=9},
                IMPROVEMENT_SOLAR_FARM={Index=12,PrereqTech='S'}},Technologies={S={Index=11}}}
            Map={GetPlotByIndex=tile,GetAdjacentPlots=function()return {} end,
                GetPlotXYWithRangeCheck=function(x,y,dx,dy,r)
                    if dy==0 and dx>=0 and dx<3 then return tile(x+dx) end end}
            Players={[3]={GetCities=function()return {Members=function()return ipairs({}) end} end,
                GetTechs=function()return {HasTech=function(_,i)return i==11 and turn>=178 end}end}}
            ImprovementBuilder={CanHaveImprovement=function(p,ix,pid)
                return p:GetImprovementType()<0 and ix==12 and pid==3 end}
            GameEvents={OnGameTurnStarted={Add=function(f)
                for t=176,178 do turn=t;f() end end}}
        """ + read(HERE/'lite_input_partners.lua'))
        self.assertFalse([r for r in events if r[0]=='CSC_TEST_SOLAR_ERROR'])
        changes=[(r[1],r[3],r[4]) for r in events if r[0]=='CSC_TEST_SOLAR_SITE']
        self.assertEqual([(t,i) for t,i,s in changes],[(175,1),(175,2),(175,3),
                         (177,1),(177,3),(178,1),(178,2)])
        self.assertTrue(changes[1][-1].endswith('false,true'))
        self.assertTrue(changes[-1][-1].endswith('true,true'))
        self.assertTrue(changes[4][-1].startswith('2,'))

    def test_job_variants_keep_base_mines_and_workshop_offers(self):
        from lite_job_edges import statement
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                INSERT INTO CSC_AI_LiteProfile VALUES(1);
                CREATE TABLE CSC_AI_LightSupply(QuarterKey,ImprovementType,MaterialClass);
                INSERT INTO CSC_AI_LightSupply VALUES
                    ('A','IMPROVEMENT_MINE','CLASS_CSC_A_SPEC'),
                    ('B','IMPROVEMENT_MINE','CLASS_CSC_B_BASE');
                CREATE TABLE Adjacency_YieldChanges(ID,AdjacentDistrict);
                INSERT INTO Adjacency_YieldChanges VALUES
                    ('CSC_AI_SUPPLY_JOB_A','DISTRICT_CSC_A_QUARTER'),
                    ('CSC_AI_SUPPLY_JOB_B','DISTRICT_CSC_B_QUARTER');
                CREATE TABLE Improvement_Adjacencies(ImprovementType,YieldChangeId);
                INSERT INTO Improvement_Adjacencies VALUES
                    ('IMPROVEMENT_MINE','CSC_AI_SUPPLY_JOB_A'),
                    ('IMPROVEMENT_MINE','CSC_AI_SUPPLY_JOB_B'),
                    ('IMPROVEMENT_FARM','CSC_AI_SUPPLY_JOB_F'),
                    ('IMPROVEMENT_FARM','CSC_AI_RETAIN_F'),
                    ('IMPROVEMENT_PLANTATION','CSC_AI_RETAIN_P');
            """)
            def rows():
                return {v for v, in db.execute('SELECT YieldChangeId FROM Improvement_Adjacencies')}
            original=rows()
            for test,removed in [('farm','CSC_AI_RETAIN_F'),('mine','CSC_AI_SUPPLY_JOB_A')]:
                db.execute('SAVEPOINT policy')
                db.execute(statement(test))
                self.assertEqual(rows(),original)
                db.execute('UPDATE CSC_AI_LiteProfile SET Workshop=0')
                db.execute(statement(test))
                self.assertEqual(original-rows(),{removed})
                db.execute('ROLLBACK TO policy')
                db.execute('RELEASE policy')

    def test_follow_the_same_city_and_deposit_through_capture(self):
        self.assertEqual(self.capture_history(1),[(1,10,1),(5,50,5)])

    def test_keep_the_rice_when_no_major_reports_the_city_at_load(self):
        self.assertEqual(self.capture_history(62),[(-1,-1,62),(5,50,5)])

    def test_follow_the_city_center_through_a_rename(self):
        self.assertEqual(self.capture_history(1,2509),[(1,10,1),(5,50,5)])

    def test_pre_settlement_survey_tracks_both_districts_after_founding(self):
        readings=[]
        history=self.capture_history(62,2509,readings)
        self.assertEqual(history,[(-1,-1,62),(5,50,5)])
        self.assertEqual(readings, [(101,'HUB','CSC_SUPPLY_REPLAY'),(101,'CAMPUS','CSC_SECONDARY')])

    def capture_history(self,initial,center=None,readings=None):
        events=[]
        vm=LuaRuntime()
        vm.globals().initial=initial
        vm.globals().anchor=center
        if readings is not None:
            vm.globals().additional='CAMPUS'
            vm.globals().survey=lambda *row:readings.append(row)
        vm.globals().record=lambda *row:events.append('\t'.join(map(str,row)))
        vm.execute("""
            local print=record
            local owner,turn=initial,100
            local case={player=5,city='KAWA',district='HUB',plot=2436,followOwners=true,center=anchor,
                        secondary=additional}
            local GameInfo={Districts={HUB={Index=6}}}
            local Game={GetCurrentGameTurn=function()return turn end}
            local city={GetName=function()return anchor and 'OTHER' or 'KAWA' end,GetID=function()return owner*10 end,
                GetX=function()return 67 end,GetY=function()return 33 end,
                GetDistricts=function()return {GetDistrict=function()return nil end} end}
            local function player(p)
                return {GetID=function()return p end,GetCities=function()return {
                    Members=function()return ipairs(owner==p and {city} or {}) end} end}
            end
            local Players={[1]=player(1),[5]=player(5)}
            local PlayerManager={GetAliveMajors=function()return {Players[1],Players[5]} end}
            local Map={GetPlotByIndex=function(i)assert(i==2436);return {
                GetResourceType=function()return 3 end,GetImprovementType=function()return -1 end,
                GetOwner=function()return owner end,IsImprovementPillaged=function()return false end} end}
            Map.GetPlot=function(x,y)return {GetIndex=function()return x+74*y end} end
            local function surveySupplyDistrict(district,cases,marker)
                assert(cases[1][1]==owner and cases[1][2]==city:GetName())
                if survey then survey(turn,district,marker) end
            end
            local nextTurn
            local Events={TurnBegin={Add=function(f)nextTurn=f end}}
        """ + read(HERE/'lite_supplier_watch.lua') + """
            owner,turn=5,101
            nextTurn()
        """)
        history=district_outcome('\n'.join(events),100,102)['supplier_history']
        return [(r['player'],r['city'],r['landowner']) for r in history]

    def test_strategy_uses_distinct_supply_hosts_in_both_arms(self):
        baseline = {LUA: SCRIPT.encode(),SQL: DATABASE.encode()}
        control, trial = [build(baseline, active) for active in (False, True)]
        self.assertEqual(control[SQL],trial[SQL])
        self.assertEqual(control[LUA].replace(b'local enabled=false',b'local enabled=true'),trial[LUA])
        sql=control[SQL].decode()
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType);
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                CREATE TABLE CSC_AI_LightSupply(ImprovementType);
                INSERT INTO CSC_AI_LightSupply VALUES ('IMPROVEMENT_FARM'),('IMPROVEMENT_FARM'),('OTHER');
                CREATE TABLE Types(Type PRIMARY KEY,Kind);
                CREATE TABLE Strategies(StrategyType,NumConditionsNeeded);
                CREATE TABLE StrategyConditions(StrategyType,ConditionFunction,StringValue);
                CREATE TABLE AiListTypes(ListType);
                CREATE TABLE AiLists(ListType,System);
                CREATE TABLE Strategy_Priorities(StrategyType,ListType);
                CREATE TABLE AiFavoredItems(ListType,Item,Favored,Value);
            """)
            db.executescript(sql[sql.index('CREATE TEMP TABLE CSC_AI_LightRequests'):sql.index(
                'DROP TABLE CSC_AI_LightRequests;')])
            self.assertEqual(verify_strategy(db),{'IMPROVEMENT_FARM':90,'OTHER':90})

    def test_only_the_mapped_unimproved_last_base_opens_the_window(self):
        for enabled in (False,True):
            payload=build({LUA:SCRIPT.encode(), SQL:DATABASE.encode()},enabled)
            script=payload[LUA].decode()
            trial=script[script.index('-- Controller only. A selected layout'):script.index('-- Exchange planning.')]
            LuaRuntime().execute("""
                local turn,resource,improvement=102,8,-1
                local seen={}
                local player={IsHuman=function()return false end,GetProperty=function(_,k)return seen[k]end,
                    SetProperty=function(_,k,v)seen[k]=v end}
                local tile={GetOwner=function()return 5 end,GetIndex=function()return 7 end,
                    GetResourceType=function()return resource end,GetImprovementType=function()return improvement end,
                    GetDistrictType=function()return -1 end}
                local ring={base=1,baseWorking=0,basePlot=tile,baseJob=true}
                local function inspectRing()return ring end
                local profiles, validHosts={}, {[1]={[8]={[3]=true}}}
                local servicePolicy={isSinglePlayer=function()return true end}
                local ask
                local GameEvents={CSC_AI_WANT_JOB={Add=function(f)ask=f end}}
                local GameInfo={Improvements={[3]={ImprovementType='JOB'}},
                    CSC_AI_LightSupply=function()local function iter(_,key)
                        if not key then return {ImprovementType='JOB'} end end
                        return iter end}
                local ImprovementBuilder={CanHaveImprovement=function()return true end}
                local Game={GetProperty=function()return 0 end,GetCurrentGameTurn=function()return turn end}
                local Players={[5]=player}
                local Map={GetPlotByIndex=function()return tile end}
                local city={GetName=function()return 'LOC_CITY_NAME_KAWA' end,GetID=function()return 4 end}
                local plan={seller=4,quarter=1,source=6,supplier=7}
                local print=function()end
            """ + trial + """
                ring.base=2
                servicePolicy.testSupplierJob(city,5,turn,{},plan)
                assert(not ask(5) and not next(seen))
                ring.base=1
                servicePolicy.testSupplierJob(city,5,turn,{},plan)
                assert(seen.CSC_AI_WANT_JOB==109)
                turn=109
                assert(ask(5)==""" + str(enabled).lower() + """)
                improvement=3
                assert(not ask(5))
                improvement=-1
                resource=-1
                assert(not ask(5))
                resource=8
                turn=110
                assert(not ask(5))
            """)
