"""Exercise the integrated standalone guard against the three-Hub conditions."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from rhai5_delivery import LUA, SQL


class PairGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        project = Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        cls.profile = {k:(project/k).read_bytes() for k in (LUA, SQL)}

    def test_completion_and_ownership_are_distinct_from_a_physical_foundation(self):
        source=self.profile[LUA].decode()
        LuaRuntime().execute("""
            local workshop=0
            local function flag(x)return x==1 or x==true end
            local GameInfo={Districts={[1]={},[2]={InternalOnly=1}}}
            local done,reads=false,0
            local districts={FindID=function(_,id)
                reads=reads+1
                assert(id==42)
                return {IsComplete=function()return done end}
            end}
            local Players={[3]={GetDistricts=function()return districts end}}
            local near={GetIndex=function()return 75 end,GetDistrictID=function()return 42 end}
        """ + source[source.index('local function districtClue('):source.index('local function geometry(')] + """
            local cache={}
            local function count(ix,pid)
                local g={clues={}}
                districtClue(g,near,ix,pid,3,cache)
                return g
            end
            assert(not count(1,2).clues.ANY_DISTRICT and not count(2,3).clues.ANY_DISTRICT and reads==0)
            local g=count(1,3)
            assert(g.clues.ANY_DISTRICT==1 and g.pendingDistricts==1)
            done=true
            assert(count(1,3).pendingDistricts==1 and reads==1)
            cache={}
            assert(not count(1,3).pendingDistricts and reads==2)
            workshop=1
            assert(count(1,2).clues.ANY_DISTRICT==1)
        """)

    def test_unfinished_district_cannot_cancel_on_rival_or_promise_customer(self):
        source=self.profile[LUA].decode()
        LuaRuntime().execute("""
            local profile={district={Index=1}}
            local landscape={}
            local city={GetID=function()return 5 end}
            local function rank()return 8 end
        """ + source[source.index('local function family(key)'):source.index('local function floorTerrains(')]
            + source[source.index('local function solveCustomerPattern('):source.index('local weightedMissMemo=')] + """
            local function row(i,clues,base)
                return {geometry={clues=clues,known=true,unknown=0,neighbors=6,index=i},baseCount=base}
            end
            local a=row(1,{FEATURE_FOREST=1},1)
            local b=row(2,{FEATURE_FOREST=1,ANY_DISTRICT=1},0)
            local function quarter()return memoizedCue({a,b},city,1,profile,3) end
            assert(quarter().target==1 and solveCustomerPattern({a,b},a))
            b.geometry.pendingDistricts=1
            assert(not quarter().target and not solveCustomerPattern({a,b},a))
            b.geometry.pendingDistricts=nil
            assert(quarter().target==1 and solveCustomerPattern({a,b},a))
            a.geometry.clues={ANY_DISTRICT=1}
            b.geometry.clues={}
            a.geometry.pendingDistricts=1
            assert(not quarter().target and not solveCustomerPattern({a,b},a))
            a.geometry.pendingDistricts=nil
            assert(quarter().target==1 and solveCustomerPattern({a,b},a))
        """)

    def test_pair_is_negative_only_and_does_not_change_terrain(self):
        sql = self.profile[SQL].decode()
        db = sqlite3.connect(':memory:')
        query=sql[sql.index('CREATE TEMP TABLE CSC_AI_LiteCustomerGuardThresholds'):sql.index('-- Signed versions of')]
        db.executescript("""
            CREATE TABLE CSC_AI_LiteProfile(Workshop);
            INSERT INTO CSC_AI_LiteProfile VALUES(0);
            CREATE TABLE District_Adjacencies (DistrictType,YieldChangeId);
            INSERT INTO District_Adjacencies VALUES ('HUB','CSC_AI_CUSTOMER_1'),
                ('HUB','CSC_AI_CUSTOMER_2'),('CAMPUS','SCIENCE');
            CREATE TABLE Terrains(TerrainType);
            INSERT INTO Terrains VALUES ('GRASS');
            CREATE TABLE Requirements(RequirementId PRIMARY KEY, RequirementType);
            CREATE TABLE RequirementArguments(RequirementId, Name, Value);
            CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY, RequirementSetType);
            CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
            CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,SubjectRequirementSetId);
            CREATE TABLE ModifierArguments(ModifierId,Name,Value);
        """ + query)
        self.assertEqual(db.execute('SELECT COUNT(*) FROM Modifiers').fetchone()[0],6)
        name='CSC_AI_GUARD_HUB__ANY_DISTRICT_AT_2'
        self.assertEqual(db.execute('SELECT ModifierType FROM Modifiers WHERE ModifierId=?',(name,)).fetchone()[0],
                         'MODIFIER_CSC_VOC_DISTRICT')
        args=dict(db.execute('SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?',(name,)))
        self.assertEqual(args,dict(DistrictType='HUB',YieldType='YIELD_CSC_AI_CUSTOMER_SITE',
                                  Amount=-1,TilesRequired=2,Description='LOC_CSC_AI_PLACEMENT_NAME'))
        self.assertEqual(db.execute("SELECT COUNT(*) FROM ModifierArguments WHERE Name='TerrainType' AND Value='GRASS'").fetchone()[0],5)
        db.executescript("""
            UPDATE CSC_AI_LiteProfile SET Workshop=1;
            DELETE FROM Modifiers;
            DELETE FROM ModifierArguments;
            DELETE FROM RequirementSetRequirements;
            DELETE FROM RequirementSets;
            DELETE FROM RequirementArguments;
            DELETE FROM Requirements;
        """ + query)
        self.assertEqual(db.execute('SELECT COUNT(*) FROM Modifiers').fetchone()[0],5)
        self.assertIsNone(db.execute('SELECT 1 FROM Modifiers WHERE ModifierId=?',(name,)).fetchone())
        db.close()

    def test_only_a_competitive_clear_alternative_with_no_equal_spill(self):
        lua=self.profile[LUA].decode()
        vm=LuaRuntime()
        vm.execute("assert(loadstring(...))",lua)
        vm.execute("""
            local workshop,servicePolicy,guardIds=0,{},{CSC_AI_GUARD_HUB__ANY_DISTRICT_AT_2=true}
            local DB={MakeHash=function(k)return k end}
            local Players={[3]={}}
            local partners={[10]={[11]=true}}
            local function visibleResource(_,res)return res>=0 end
            local city={GetID=function()return 7 end}
            local host={Index=11,DistrictType='HUB'}
            local values={3,2,0}
            local Game={GetCurrentGameTurn=function()return 84 end}
            local function print()end
            local ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(_,_,tile)
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=values[tile],YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            local Map={GetAdjacentPlot=function()return nil end}
        """ + lua[lua.index('local ordinaryYields='):lua.index('-- Local building forecasts for both Lite profiles.')] + """
            local state={visibleResources={}}
            local resource=-1
            local function row(i,n)
                local p={GetResourceType=function()return resource end,
                    GetX=function()return i end,GetY=function()return 0 end}
                return {site={index=i,plot=p},geometry={known=true,clues={ANY_DISTRICT=n},index=i},owned=i~=3}
            end
            local function test(n,unseen)
                local risk,clear,frontier=row(1,2),row(2,1),row(3,n)
                risk.threatened=true
                risk.site.lastBase={[43]=10}
                frontier.geometry.known=not unseen
                frontier.geometry.unknown=unseen or 0
                return servicePolicy.guardLastBase(city,3,host,{clear,frontier,risk},state)
            end
            local clue,target,anchor,gap,spill=test(2)
            assert(clue=='ANY_DISTRICT_AT_2' and target==1 and anchor==2 and gap==1 and spill==1)
            assert(not test(4) and not test(1,1) and test(0,1))
            values[3]=2;assert(not test(2))
            values[2]=1;assert(not test(0))
            values[2]=2;resource=5;assert(not test(0))
            resource=-1;state.actualCustomer={host=11};assert(not test(0))
            state.actualCustomer=nil;state.chosenExchange={source=2};assert(not test(0))
            state.chosenExchange=nil;workshop=1;assert(not test(0))
        """)
