import sqlite3
from unittest import TestCase

from lupa.lua51 import LuaRuntime

from lite_repair_forecast import build, GATES, LUA, SQL
from test_lite_lifecycle import LUA as SCRIPT
from rhai5_saved_building_replay import trade_observer


class RepairForecast(TestCase):
    def test_trial_changes_only_the_offer_and_preserves_receipts(self):
        # Reconstruct the earlier pair reader before injecting either
        # diagnostic. The real planner is tested independently below.
        start = SCRIPT.index('            -- The same private +48 and +96 switches')
        end = SCRIPT.index('            if localSeller and complete and not hasSeller', start)
        # The historical experiment predates the Stage 4 supply argument.
        original = (SCRIPT[:start]+SCRIPT[end:]).replace('links,hostComplete,ring)', 'links,hostComplete)')
        baseline = {LUA: original.encode(), SQL: b''}
        off, on = [build(baseline, enabled) for enabled in (False, True)]
        self.assertEqual(off[SQL], on[SQL])
        self.assertEqual(off[LUA].replace(b'local allowRepairOffer=false',b'local allowRepairOffer=true'),on[LUA])
        self.assertEqual(trade_observer(),trade_observer(False,False))
        LuaRuntime().compile(trade_observer(repairs=True))
        for enabled, script in enumerate((off[LUA],on[LUA])):
            code=script.decode()
            body=code[code.index('    -- The city can pursue another spatial layout'):code.index('    local function sourceReady(')]
            self.check_sides(body,enabled)

    def test_integrated_repair_is_local_and_needs_the_other_side(self):
        body=SCRIPT[SCRIPT.index('    -- The city can pursue another spatial layout'):SCRIPT.index('    local function sourceReady(')]
        self.check_sides(body,1)

    def check_sides(self,body,enabled):
        LuaRuntime().execute("""
local seller={Index=1,Hash=101,BuildingType='PRODUCER'}
local buyer={Index=2,Hash=102,BuildingType='CUSTOMER'}
local link={seller=seller,buyer=buyer,service=true,paired=true,stage=3}
local Game={GetCurrentGameTurn=function()return 90 end}
local function print()end
local hurt={[1]=true}
local locations={40,41}
local stock={HasBuilding=function()return true end,IsPillaged=function(_,i)return hurt[i] end,
    GetBuildingLocation=function(_,i)return locations[i] end}
local function city(n)return {GetID=function()return n end,GetBuildings=function()return stock end}end
local source,customer=city(1),city(2)
local function plot(n)return {GetIndex=function()return n end}end
local function operating(_,item,p)return not hurt[item.Index] and locations[item.Index]==p:GetIndex() end
local allowed=true
local function canCityProduce(_,_,_,cid,hash)return allowed and hash==cid+100 end
""" + body + """
local enabled=...==1
local function check(owner,ready)
    local snapshot={}
    inspectPair(owner,5,{},snapshot,source,plot(40),true,customer,plot(41),{link},ready~=false)
    return buildingSlots(snapshot)
end
local first=check(source)
assert(enabled and first and first.name=='PRODUCER' and first.band==4 or not enabled and not first)
assert(not check(customer) and not check(source,false))
locations[1]=43;assert(not check(source));locations[1]=40
hurt[2]=true;assert(not check(source) and not check(customer))
hurt[1]=false
local second=check(customer)
assert(enabled and second and second.name=='CUSTOMER' and second.band==4 or not enabled and not second)
allowed=false;assert(not check(customer))
allowed=true;link.service=false;assert(not check(customer))
link.service=true;hurt[2]=false;assert(not check(customer) and not check(source))
""",enabled)

    def test_gate_is_shared_only_by_eligible_buildings(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,Stage,Role);
                CREATE TABLE Requirements(RequirementId,RequirementType,Inverse);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Mill',2,'producer'),('Mill',2,'producer'),('Temple',3,'customer'),('Late',4,'producer');
                INSERT INTO Requirements SELECT DISTINCT 'CSC_AI_READY_'||BuildingType||'_MISSING',
                    'REQUIREMENT_CITY_HAS_BUILDING',1 FROM CSC_AI_LightInvestments;
            """ + GATES)
            self.assertEqual(db.execute("SELECT * FROM RequirementArguments ORDER BY 1").fetchall(),
                [('CSC_AI_READY_Mill_MISSING','MustBeFunctioning','1'),
                 ('CSC_AI_READY_Temple_MISSING','MustBeFunctioning','1')])
