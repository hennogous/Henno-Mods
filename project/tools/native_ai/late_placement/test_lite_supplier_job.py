"""Use the real controller overlay to check activation, expiration and data bindings."""
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from lite_supplier_job import LUA, SQL, build, verify_strategy
from test_lite_lifecycle import LUA as SCRIPT, SQL as DATABASE


class SupplierJobTests(unittest.TestCase):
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
