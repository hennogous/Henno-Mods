"""A legal replacement district needs both a placement clue and an investment listener."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime


HERE = Path(__file__).parent


class UniqueDistrictStrategy(unittest.TestCase):
    def test_replacement_without_a_unique_building_gets_one_matching_listener(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CSC_AI_LightInvestments(DistrictType, Role, BuildingType);
            CREATE TABLE DistrictReplaces(CivUniqueDistrictType, ReplacesDistrictType);
            CREATE TABLE Buildings(BuildingType, PrereqTech, PrereqCivic);
            CREATE TABLE Types(Type PRIMARY KEY, Kind);
            CREATE TABLE Strategies(StrategyType PRIMARY KEY, NumConditionsNeeded);
            CREATE TABLE StrategyConditions(StrategyType, ConditionFunction, StringValue);
            CREATE TABLE AiListTypes(ListType PRIMARY KEY);
            CREATE TABLE AiLists(ListType PRIMARY KEY, System);
            CREATE TABLE Strategy_Priorities(StrategyType, ListType);
            CREATE TABLE AiFavoredItems(ListType, Item, Favored, Value);
            INSERT INTO CSC_AI_LightInvestments VALUES
                ('HARBOR','customer','LIGHTHOUSE'),('HARBOR','customer','SHIPYARD'),
                ('DISTRICT_CITY_CENTER','customer','GRANARY');
            INSERT INTO DistrictReplaces VALUES
                ('COTHON','HARBOR'),('UNRELATED','CAMPUS'),('CAPITAL','DISTRICT_CITY_CENTER');
        """)
        db.executescript((HERE / 'ai_lite_investment_types.sql').read_text())
        rows = db.execute("""
            SELECT Item, System, StringValue FROM AiFavoredItems
            JOIN AiLists USING (ListType) JOIN Strategy_Priorities USING (ListType)
            JOIN StrategyConditions USING (StrategyType)
            WHERE Favored = 1 ORDER BY Item
        """).fetchall()
        self.assertEqual(rows, [(x, 'Districts', 'CSC_AI_WANT_'+x) for x in ('COTHON','HARBOR')])
        vm = LuaRuntime()
        vm.globals().items = vm.table_from([vm.table(Item=i, System=s) for i,s,_ in rows])
        source = (HERE / 'ai_lite_chain_opportunities.lua').read_text()
        vm.execute("""
            GameInfo={CSC_AI_LiteInvestmentTypes=function()
                local i=0;return function() i=i+1;return items[i] end end}
            servicePolicy={};listeners={};requests={}
            function listen(item) listeners[item]=true end
            function request(p,c,t,item) assert(listeners[item]);table.insert(requests,item) end
        """ + source.split('local previousPartner',1)[0])
        vm.execute("""
            servicePolicy.wantDistrict(1,2,3,'COTHON')
            servicePolicy.wantDistrict(1,2,3,'UNRELATED')
            assert(#requests==1 and requests[1]=='COTHON')
        """)
