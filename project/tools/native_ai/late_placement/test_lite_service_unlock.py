"""Exercise the shipped Lite research reader and its native strategy callbacks."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

CSC = Path(__file__).resolve().parents[4] / 'Civ Supply Chains'
SQL = (CSC/'Data/CSC_Q_ALL_AI_Lite.sql').read_text(encoding='utf-8-sig')
LUA = (CSC/'Lua_UI/AI/CSC_AI_Lite.lua').read_text(encoding='utf-8-sig')


class ServiceResearch(unittest.TestCase):
    def database(self, workshop):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CSC_AI_LiteProfile(Workshop);
            CREATE TABLE CSC_AbilityAttachModifiers(ModifierId,AbilityIconTarget);
            CREATE TABLE CSC_QuarterFlowBuildings(QuarterKey,BuildingType);
            CREATE TABLE CSC_QuarterWonderServices(ActivationProperty,HostType);
            CREATE TABLE Buildings(BuildingType);
            CREATE TABLE BuildingModifiers(BuildingType,ModifierId);
            CREATE TABLE Modifiers(ModifierId,ModifierType,OwnerRequirementSetId,SubjectRequirementSetId);
            CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
            CREATE TABLE RequirementSets(RequirementSetId,RequirementSetType);
            CREATE TABLE Requirements(RequirementId,RequirementType,Inverse);
            CREATE TABLE RequirementArguments(RequirementId,Name,Value);
            CREATE TABLE Civics(CivicType,Cost);
            CREATE TABLE Technologies(TechnologyType,Cost);
            CREATE TABLE CivicPrereqs(Civic,PrereqCivic);
            CREATE TABLE TechnologyPrereqs(Technology,PrereqTech);
            CREATE TABLE Improvement_ValidResources(ImprovementType);
            CREATE TABLE Improvement_ValidTerrains(ImprovementType);
            CREATE TABLE Improvement_ValidFeatures(ImprovementType);
            CREATE TABLE Types(Type PRIMARY KEY,Kind);
            CREATE TABLE Yields(YieldType,Name,IconString,OccupiedCityChange,DefaultValue);
            CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            CREATE TABLE CivicModifiers(CivicType,ModifierId);
            CREATE TABLE TechnologyModifiers(TechnologyType,ModifierId);
            CREATE TABLE Strategies(StrategyType,NumConditionsNeeded);
            CREATE TABLE StrategyConditions(StrategyType,ConditionFunction,StringValue,ThresholdValue,Forbidden,Exclusive);
            CREATE TABLE Strategy_Priorities(StrategyType,ListType);
            CREATE TABLE AiListTypes(ListType);
            CREATE TABLE AiLists(ListType,System);
            CREATE TABLE AiFavoredItems(ListType,Item,Favored,Value);
            INSERT INTO CSC_QuarterFlowBuildings VALUES ('X','SRC');
            INSERT INTO CSC_AbilityAttachModifiers VALUES
                ('A','BUILDING_CSC_X_STAGE_2_SERVICE'),('B','BUILDING_CSC_X_STAGE_4_SERVICE');
            INSERT INTO BuildingModifiers VALUES ('SRC','A'),('SRC','B');
            INSERT INTO Modifiers VALUES ('A','attach','early','customer'),('B','attach','late','venue');
            INSERT INTO Civics VALUES ('IDEA',50);
            INSERT INTO Technologies VALUES ('SCIENCE',1370);
            INSERT INTO Buildings VALUES ('BUY');
            INSERT INTO CSC_QuarterWonderServices VALUES ('ready','WONDER');
            INSERT INTO RequirementSetRequirements VALUES
                ('early','civic'),('early','supply'),('supplySet','base'),
                ('late','tech'),('late','base'),('late','spec'),('customer','host'),('venue','property');
            INSERT INTO RequirementArguments VALUES
                ('civic','CivicType','IDEA'),('tech','TechnologyType','SCIENCE'),
                ('supply','RequirementSetId','supplySet'),('supply','Count',2),
                ('supply','CollectionType','COLLECTION_PLAYER_IMPROVEMENTS'),
                ('base','Tag','CLASS_CSC_X_BASE'),('spec','Tag','CLASS_CSC_X_SPEC'),
                ('host','BuildingType','BUY'),('property','PropertyName','ready');
        """)
        db.execute('INSERT INTO CSC_AI_LiteProfile VALUES (?)', (workshop,))
        db.executescript(SQL[SQL.index('-- Service research (standalone'):])
        return db

    def test_farm_cooldowns_remain_independent_for_all_mapped_industries(self):
        from lite_research_pool import channel_report
        db=self.database(0)
        db.executescript("""
            CREATE TABLE CSC_AI_LightSupply(QuarterKey,ImprovementType);
            CREATE TABLE Improvement_Adjacencies(ImprovementType,YieldChangeId);
            CREATE TABLE Adjacency_YieldChanges(ID PRIMARY KEY,Description,YieldType,YieldChange,
                                                TilesRequired,AdjacentDistrict);
        """)
        for industry in 'ABCDEFGH':
            for job in ('IMPROVEMENT_FARM','OTHER'):
                key='CSC_AI_SUPPLY_JOB_'+industry+job
                db.execute('INSERT INTO CSC_AI_LightSupply VALUES (?,?)',(industry,job))
                db.execute('INSERT INTO Improvement_Adjacencies VALUES (?,?)',(job,key))
                db.execute('INSERT INTO Adjacency_YieldChanges(ID,AdjacentDistrict) VALUES (?,?)',
                           (key,'DISTRICT_CSC_'+industry+'_QUARTER'))
        db.executescript(SQL[SQL.index('CREATE TABLE CSC_AI_RecoverJobs'):SQL.index('-- Service research (standalone')])
        self.assertEqual(db.execute("""SELECT Job,COUNT(*),COUNT(DISTINCT Signal),COUNT(DISTINCT Strategy)
            FROM CSC_AI_RecoverJobs GROUP BY Job ORDER BY Job""").fetchall(),
            [('IMPROVEMENT_FARM',8,1,8),('OTHER',8,1,1)])
        report=channel_report(db,grouped=True)
        self.assertEqual((report['total'],len(report['research']),len(report['recovery'])),(4,2,16))
        db.execute("DELETE FROM Adjacency_YieldChanges WHERE ID='CSC_EXTRA_CSC_AI_SUPPLY_JOB_AOTHER'")
        with self.assertRaisesRegex(RuntimeError,'Incomplete repair'):
            channel_report(db,grouped=True)

    def test_group_only_resource_jobs_and_keep_cooldown_keys(self):
        from lite_research_pool import channel_report
        db=self.database(0)
        db.executescript("""
            CREATE TABLE CSC_AI_LightSupply(QuarterKey,ImprovementType);
            CREATE TABLE Improvement_Adjacencies(ImprovementType,YieldChangeId);
            CREATE TABLE Adjacency_YieldChanges(ID PRIMARY KEY,Description,YieldType,YieldChange,
                                                TilesRequired,AdjacentDistrict);
            INSERT INTO Improvement_ValidTerrains VALUES ('IMPROVEMENT_FARM');
            INSERT INTO Improvement_ValidFeatures VALUES ('MINE');
        """)
        for job in ['IMPROVEMENT_FARM','MINE','CAMP','PASTURE']:
            db.execute('INSERT INTO Improvement_ValidResources VALUES (?)',(job,))
            for industry in ('X','Y'):
                key='CSC_AI_SUPPLY_JOB_'+industry+job
                db.execute('INSERT INTO CSC_AI_LightSupply VALUES (?,?)',(industry,job))
                db.execute('INSERT INTO Improvement_Adjacencies VALUES (?,?)',(job,key))
                db.execute('INSERT INTO Adjacency_YieldChanges(ID,AdjacentDistrict) VALUES (?,?)',
                           (key,'DISTRICT_CSC_'+industry+'_QUARTER'))
        db.executescript(SQL[SQL.index('CREATE TABLE CSC_AI_RecoverJobs'):SQL.index('-- Service research (standalone')])
        report=channel_report(db,grouped=True)
        self.assertEqual(len(report['recovery']),8)
        self.assertEqual(len({r[2] for r in report['recovery']}),3)
        self.assertEqual(len({r[3] for r in report['recovery']}),5)
        db.execute("INSERT INTO Improvement_ValidTerrains VALUES ('CAMP')")
        with self.assertRaisesRegex(RuntimeError,'Incorrect recovery group'):
            channel_report(db,grouped=True)
        vm=LuaRuntime()
        vm.compile(LUA)
        gate=LUA[LUA.index('    local function limitSignals('):LUA.index('    local function restoreInput(')]
        vm.execute("local recoverySignals={x='farm',y='farm',z='pasture'}\nlocal requests={'x','y','z'}\n"+gate+"""
            local state={y=1,x=1,z=1,topic=2}
            limitSignals(state)
            assert(state.x==1 and not state.y and state.z==1 and state.topic==2)
            state={y=1}
            limitSignals(state)
            assert(state.y==1)
            -- Preparation may have the lower ID. The operating pair still
            -- gets the Farm, and the independent Pasture can proceed.
            state={y=1}
            limitSignals(state,{x=1,y=1,z=1})
            assert(not state.x and state.y==1 and state.z==1)
            state={}
            limitSignals(state,{y=1,x=1})
            assert(state.x==1 and not state.y)
        """)

    def test_authored_topics_counts_and_impossible_payout(self):
        db = self.database(0)
        self.assertEqual(db.execute('SELECT Topic,Customer,BaseCount,SpecCount FROM CSC_AI_ServiceResearch ORDER BY 1').fetchall(),
                         [('IDEA','BUY',2,0),('SCIENCE','WONDER',1,1)])
        self.assertEqual(db.execute('SELECT CivicType FROM CivicModifiers').fetchall(), [('IDEA',)])
        self.assertEqual(db.execute('SELECT TechnologyType FROM TechnologyModifiers').fetchall(), [('SCIENCE',)])
        self.assertEqual(db.execute('SELECT COUNT(*) FROM StrategyConditions').fetchone(), (8,))
        self.assertEqual(db.execute("SELECT Value FROM ModifierArguments WHERE Name='Amount' ORDER BY 1").fetchall(),
                         [(64,),(400,)])
        for table in ('CivicModifiers','TechnologyModifiers'):
            conditions = db.execute(f"""SELECT RequirementSetType,RequirementType,Value,Inverse
                FROM {table} JOIN Modifiers USING(ModifierId)
                JOIN RequirementSets ON RequirementSetId=SubjectRequirementSetId
                JOIN RequirementSetRequirements USING(RequirementSetId)
                JOIN Requirements USING(RequirementId) JOIN RequirementArguments USING(RequirementId)
                ORDER BY Inverse""").fetchall()
            self.assertEqual(conditions, [('REQUIREMENTSET_TEST_ALL','REQUIREMENT_PLAYER_HAS_CIVIC',
                                           'CIVIC_FUTURE_CIVIC',i) for i in (0,1)])

    def test_workshop_has_no_new_research_inputs(self):
        db = self.database(1)
        for table in ('CSC_AI_ServiceResearch','Types','Yields','Strategies','AiFavoredItems',
                      'CivicModifiers','TechnologyModifiers','RequirementSets'):
            self.assertEqual(db.execute('SELECT * FROM '+table).fetchall(), [], table)

    def test_pooling_jobs_keeps_both_host_edges_and_a_single_listener(self):
        sql=SQL
        db=self.database(0)
        db.executescript("""
            CREATE TABLE CSC_AI_LightSupply(QuarterKey, ImprovementType);
            CREATE TABLE Improvement_Adjacencies(ImprovementType,YieldChangeId);
            CREATE TABLE Adjacency_YieldChanges(ID PRIMARY KEY,Description,YieldType,YieldChange,
                                                TilesRequired,AdjacentDistrict);
            INSERT INTO CSC_AI_LightSupply VALUES ('X','F'),('X','F'),('Y','F'),('Y','G');
            INSERT INTO Improvement_Adjacencies VALUES
                ('F','CSC_AI_SUPPLY_JOB_1'),('F','CSC_AI_SUPPLY_JOB_2'),('G','CSC_AI_SUPPLY_JOB_3');
            INSERT INTO Adjacency_YieldChanges(ID,AdjacentDistrict) VALUES
                ('CSC_AI_SUPPLY_JOB_1','DISTRICT_CSC_X_QUARTER'),
                ('CSC_AI_SUPPLY_JOB_2','DISTRICT_CSC_Y_QUARTER'),
                ('CSC_AI_SUPPLY_JOB_3','DISTRICT_CSC_Y_QUARTER');
        """)
        db.executescript(sql[sql.index('CREATE TABLE CSC_AI_RecoverJobs'):sql.index('-- Service research (standalone')])
        self.assertEqual(db.execute('SELECT COUNT(*) FROM CSC_AI_RecoverJobs').fetchone()[0],3)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM Yields WHERE YieldType GLOB 'YIELD_CSC_AI_RECOVER_*'").fetchone()[0],2)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM Strategies WHERE StrategyType GLOB 'CSC_AI_RECOVER_*'").fetchone()[0],2)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM AiFavoredItems WHERE Item GLOB 'YIELD_CSC_AI_RECOVER_*'").fetchone()[0],4)
        self.assertEqual(db.execute("""SELECT COUNT(*) FROM CSC_AI_RecoverJobs j
            JOIN Adjacency_YieldChanges a ON a.ID='CSC_EXTRA_' || j.Origin AND a.YieldType=j.Signal
            AND a.AdjacentDistrict=j.Host AND a.YieldChange=4""").fetchone()[0],3)
        lua=LUA
        setup=lua[lua.index('    local recovery={}'):lua.index('    local function limitSignals(')]
        body=lua[lua.index('    for _,strategy in ipairs(requests) do register'):lua.index('-- On load, process any saved urgent')]
        vm=LuaRuntime()
        vm.compile(lua)
        vm.execute("""do
            local rows={{Host='B',Job='G',Strategy='G'},{Host='A',Job='F',Strategy='F'},
                        {Host='B',Job='F',Strategy='F'}}
            local GameInfo={Districts={A={Index=1},B={Index=2}},Improvements={F={Index=1},G={Index=2}},
                CSC_AI_RecoverJobs=function()
                    local i=0
                    return function() i=i+1;return rows[i] end
                end}
            local seen={}
            local function register(k,v)assert(not seen[k] and v==k);seen[k]=true end
        """ + setup + body.rstrip()[:-3] + "assert(seen.F and seen.G and requests[1]=='F') end")

    def test_recovery_job_maps_are_private_and_deduplicated(self):
        for workshop in (0,1):
            db=self.database(workshop)
            db.executescript("""
                CREATE TABLE CSC_AI_LightSupply(QuarterKey, ImprovementType);
                CREATE TABLE Improvement_Adjacencies(ImprovementType,YieldChangeId);
                CREATE TABLE Adjacency_YieldChanges(ID PRIMARY KEY,Description,YieldType,YieldChange,
                                                    TilesRequired,AdjacentDistrict);
                INSERT INTO CSC_AI_LightSupply VALUES ('X','F'),('X','F'),('X','G'),('X','H');
                INSERT INTO Improvement_Adjacencies VALUES
                    ('F','CSC_AI_SUPPLY_JOB_1'),('G','CSC_AI_SUPPLY_JOB_2'),('H','UNRELATED');
                INSERT INTO Adjacency_YieldChanges(ID,AdjacentDistrict) VALUES
                    ('CSC_AI_SUPPLY_JOB_1','DISTRICT_CSC_X_QUARTER'),
                    ('CSC_AI_SUPPLY_JOB_2','DISTRICT_CSC_X_QUARTER'),
                    ('UNRELATED','DISTRICT_CSC_X_QUARTER');
            """)
            db.executescript(SQL[SQL.index('CREATE TABLE CSC_AI_RecoverJobs'):SQL.index('-- Service research (standalone')])
            rows=db.execute("""SELECT j.Job,a.YieldChange,d.Value,b.Value
                FROM CSC_AI_RecoverJobs j JOIN Adjacency_YieldChanges a ON a.YieldType=j.Signal
                JOIN AiFavoredItems d ON d.ListType='DefaultYieldBias' AND d.Item=j.Signal
                JOIN AiFavoredItems b ON b.ListType=j.Bias AND b.Item=j.Signal
                JOIN Strategy_Priorities s ON s.StrategyType=j.Strategy AND s.ListType=j.Bias
                ORDER BY j.Job""").fetchall()
            self.assertEqual(rows,[] if workshop else [('F',4,-100,125),('G',4,-100,125)])

    def runtime(self, repair=False, trial=None):
        vm = LuaRuntime()
        vm.execute("""
            workshop=0; turn=1; eligible=true; scans=0; base=1; spec=1; calls={}
            local function rows(t)
                return function() local i=0; return function() i=i+1;return t[i] end end
            end
            local early={Producer='P',Customer='B',Topic='C',Service='S',BaseCount=1,SpecCount=0}
            local late={Producer='P',Customer='B',Topic='T',Service='Z',BaseCount=1,SpecCount=1}
            local venue={Producer='P',Customer='W',Topic='T',Service='V',BaseCount=1,SpecCount=1}
            GameInfo={BuildingReplaces=rows({{ReplacesBuildingType='B',CivUniqueBuildingType='U'}}),
                CSC_AI_ServiceResearch=rows({early,early,late,venue}),Civics={C={Index=1}},
                Technologies={T={Index=2}},Districts={Q={Index=4}},
                Buildings={P={Index=1,PrereqDistrict='Q'},B={Index=2,BuildingType='B'},
                           U={Index=3},W={Index=4,IsWonder=true}}}
            profiles={[4]={}}
            GameEvents=setmetatable({},{__index=function(_,k)return {Add=function(f)calls[k]=f end}end})
            CSC_AI_EconomyFacts={ServiceCatalogue=function()return {byService={}}end}
            Game={GetCurrentGameTurn=function()return turn end}
            function eligibleSeat()return eligible end
            function logLite(_,_,_,err)error(err)end
            function inspectRing() scans=scans+1;return {baseWorking=base,specWorking=spec} end
            function plot(i,item)
                local d={IsComplete=function()return true end,IsPillaged=function()return false end,
                    GetX=function()return i end,GetY=function()return 0 end}
                local p={GetIndex=function()return i end,GetOwner=function()return 3 end,
                    GetDistrictType=function()return 5 end,GetX=d.GetX,GetY=d.GetY,
                    GetWonderType=function()return item end,IsWonderComplete=function()return built end}
                p.city={GetOwner=p.GetOwner,GetDistricts=function()return {GetDistrict=function()return d end}end,
                    GetBuildings=function()return {HasBuilding=function(_,id)return id==item end,
                        IsPillaged=function()return p.broken end,GetBuildingLocation=p.GetIndex}end}
                return p
            end
            q=plot(10,1);a=plot(11,2);b=plot(12,3);w=plot(13,4);neighbors={[0]=a}
            Cities={GetPlotPurchaseCity=function(p)return p.city end}
            Map={GetPlot=function()return q end,GetAdjacentPlot=function(x,y,k)return neighbors[k] end}
            Players={[3]={IsMajor=function()return true end,IsAlive=function()return true end,
                GetCulture=function()return {HasCivic=function()return civic end}end,
                GetTechs=function()return {HasTech=function()return tech end}end,
                GetCities=function()return {Members=function()return ipairs({q.city})end}end}}
        """)
        lua=trial or LUA
        if repair:
            vm.execute("""
                GameInfo.Improvements={I={Index=12}}
                GameInfo.CSC_AI_RecoverJobs=function()
                    local job={Host='Q',Job='I',Strategy='CSC_AI_RECOVER_JOB'}
                    return function() local row=job;job=nil;return row end
                end
                base=0;damaged=true;civic=true;tech=true
                function inspectRing(_,_,_,snapshot,needsJobs)
                    local job=needsJobs and snapshot.recovery and (damaged or empty)
                        and {plot=1,job=12,repair=damaged} or nil
                    return {baseWorking=base,specWorking=spec,base=1,spec=1,
                        baseRecovery=job,specRecovery=job}
                end
            """)
        vm.execute(lua[lua.index('-- Service research.'):lua.index('-- On load, process any saved urgent')])
        return vm

    def test_only_shared_operating_input_earns_replay_retention(self):
        from lite_shared_supply_trial import keep_shared
        from rhai5_delivery import LUA as code
        trial=keep_shared({code:LUA.encode()})[code].decode()
        vm=self.runtime(repair=True,trial=trial)
        vm.execute("""
            local f=calls.CSC_AI_RECOVER_JOB
            local tile={GetIndex=function()return 999 end,GetImprovementType=function()return 12 end}
            local inspect=inspectRing
            function inspectRing(...)
                local r=inspect(...)
                r.basePlot=tile
                return r
            end
            base=1;damaged=false;spec=0;tech=false
            assert(not f(3,1)) -- duplicated definition, single recipient
            turn=2;neighbors[1]=b;assert(f(3,1))
            turn=3;base=2;assert(not f(3,1))
            turn=4;base=1;b.broken=true;assert(not f(3,1))
            turn=5;b.broken=false;civic=false;assert(not f(3,1))
            turn=6;civic=true;damaged=true;base=0;assert(f(3,1))
            turn=7;damaged=false;assert(not f(3,1))
        """)

    def test_recovery_closes_and_reopens_only_for_a_restorable_service(self):
        self.runtime(repair=True).execute("""
            local f=calls.CSC_AI_RECOVER_JOB
            assert(f(3,1) and not f(3,101))
            turn=2;damaged=false;base=1;assert(not f(3,1))
            turn=3;damaged=true;base=0;assert(f(3,1))
            turn=4;a.broken=true;assert(not f(3,1))
            turn=5;a.broken=false;spec=0;civic=false;assert(not f(3,1))
            turn=6;base=1;assert(f(3,1))
            turn=7;spec=1;assert(not f(3,1))
            turn=8;damaged=false;empty=true;base=0;civic=true;assert(f(3,1))
            turn=9;empty=false;assert(not f(3,1))
        """)

    def test_prepare_base_before_seller_uses_local_queue_without_counting_a_sale(self):
        vm=self.runtime(repair=True)
        vm.execute(LUA[LUA.index('local function canCityProduce('):
                       LUA.index('for row in GameInfo.CSC_QuarterCustomerBuildings()')]
                   + ' _G.canCityProduce=canCityProduce')
        vm.execute("""
            local f=calls.CSC_AI_RECOVER_JOB
            local c=calls.CSC_LiteResearch_C
            local working=q.city.GetBuildings
            local queries=0
            q.city.GetBuildings=function()return {HasBuilding=function()return false end}end
            q.city.GetID=function()return 45 end
            GameInfo.Buildings.P.Hash=333
            local ui={CanProduceItem=function(pid,cid,h)
                assert(pid==3 and cid==45 and h==333)
                queries=queries+1
                return available
            end}
            assert(not f(3,1)) -- no local queue bridge
            ExposedMembers={CSC_Adjacency=ui}
            turn=2;available=false;assert(not f(3,1) and queries==1)
            turn=3;available=true;neighbors={[0]=b} -- neighboring city's unique buyer
            assert(f(3,1) and not f(3,101) and not c(3,1) and queries==2)
            turn=4;civic=false;assert(not f(3,1) and not c(3,1)) -- no Stage 4 fallback
            turn=5;civic=true;base=1;assert(not f(3,1))
            turn=6;base=0;damaged=false;assert(not f(3,1)) -- no job
            turn=7;empty=true;b.broken=true;assert(not f(3,1) and queries==2)
            turn=8;b.broken=false;assert(f(3,1) and queries==3)
            turn=9;q.city.GetBuildings=working;q.broken=true;assert(not f(3,1))
            turn=10;q.broken=false;assert(f(3,1) and queries==3)
        """)

    def test_independent_links_and_loss(self):
        self.runtime().execute("""
            local c,t=calls.CSC_LiteResearch_C,calls.CSC_LiteResearch_T
            assert(c(3,1) and not c(3,2) and t(3,1) and scans==1)
            neighbors[1]=b;turn=2;assert(c(3,2) and not c(3,102) and t(3,2))
            spec=0;turn=3;assert(c(3,2) and not t(3,1) and t(3,101))
            a.broken=true;turn=4;assert(c(3,1) and c(3,102))
            q.broken=true;turn=5;assert(c(3,101))
            q.broken=false;base=0;turn=6;assert(not c(3,1))
            base=1;spec=1;civic=true;turn=7;assert(c(3,101) and t(3,1))
            tech=true;turn=8;assert(t(3,101))
        """)

    def test_wonder_requires_completion_and_ai_seat(self):
        self.runtime().execute("""
            local t=calls.CSC_LiteResearch_T
            neighbors={[0]=w};assert(not t(3,1))
            built=true;turn=2;assert(t(3,1))
            eligible=false;turn=3;assert(not t(3,1) and t(3,101))
        """)
