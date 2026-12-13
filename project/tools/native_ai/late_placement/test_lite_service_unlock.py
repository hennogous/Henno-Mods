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

    def runtime(self, repair=None):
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
        lua=LUA
        if repair is not None:
            from lite_repair_trial import variant
            import rhai5_delivery as delivery
            data=variant({delivery.LUA:lua.encode(),delivery.SQL:SQL.encode()},repair)
            lua=data[delivery.LUA].decode()
            vm.execute("""
                GameInfo.Improvements={I={Index=12}}
                GameInfo.CSC_AI_RecoverJobs=function()
                    local job={Host='Q',Job='I',Strategy='CSC_AI_RECOVER_JOB'}
                    return function() local row=job;job=nil;return row end
                end
                base=0;damaged=true;civic=true;tech=true
                function inspectRing()
                    return {baseWorking=base,specWorking=spec,baseJob=damaged,basePlot={
                        GetIndex=function()return 1 end,GetImprovementType=function()return 12 end,
                        IsImprovementPillaged=function()return damaged end}}
                end
            """)
        vm.execute(lua[lua.index('-- Service research.'):lua.index('-- On load, process any saved urgent')])
        return vm

    def test_repair_trial_closes_and_reopens_only_for_a_restorable_service(self):
        for enabled in (False,True):
            self.runtime(repair=enabled).execute("""
                local active=...
                local f=calls.CSC_AI_RECOVER_JOB
                assert(f(3,1)==active and f(3,101)~=active)
                turn=2;damaged=false;base=1;assert(not f(3,1))
                turn=3;damaged=true;base=0;assert(f(3,1)==active)
                turn=4;a.broken=true;assert(not f(3,1))
                turn=5;a.broken=false;spec=0;civic=false;assert(not f(3,1))
                turn=6;civic=true;base=1;assert(not f(3,1))
            """,enabled)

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
