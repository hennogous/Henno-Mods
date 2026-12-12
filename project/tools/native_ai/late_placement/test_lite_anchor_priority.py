from unittest import TestCase

from lupa.lua51 import LuaRuntime

from driver import HERE, read


class RivalPricing(TestCase):
    def test_scoped_discount_and_protected_alternatives(self):
        LuaRuntime().execute("""
local serviceHosts,replacements={},{}
local buyerByHost={[36]={[0]={{building={Index=17,BuildingType='BUILDING_GRANARY'}}}}}
local current,operating='UNIT_SETTLER',0
local function operatingBuyer() return operating end
local Game={GetCurrentGameTurn=function()return 20 end}
local function print()end
local queue={CurrentlyBuilding=function()return current end}
local Cities={GetPlotPurchaseCity=function()return {GetID=function()return 7 end,
    GetBuildQueue=function()return queue end} end}
""" + read(HERE/'lite_anchor_priority.lua') + """
local cityCenter={GetDistrictType=function()return 0 end}
local ring={base=1,hosts={cityCenter}}
local plan={step='quarter',working=true,quarter=37,source=2375}
local snapshot={chosenExchange=plan,supplierRings={[36]={[2447]=ring}}}
local sites={{geometry={index=2447,clues={RIVER=1,IMPROVEMENT_FARM=2}}}}
local cue={target=2447,gain=12,margin=6,floor=true,rules={'P_RIVER','P_IMPROVEMENT_FARM','N_TERRAIN_COAST'}}
local function run()
    return anchorPriority(snapshot,1,{district={Index=36}},sites,cue,{[37]={target=2375,gain=12}})
end
local reduced=run()
assert(reduced.gain==6 and reduced.floor and #reduced.rules==2 and reduced.rules[2]=='N_TERRAIN_COAST')
assert(cue.gain==12 and #cue.rules==3)
operating=12;assert(not run())
operating=0;current='BUILDING_GRANARY';assert(not run())
current=nil;assert(not run())
current='UNIT_SETTLER';ring.base=3;assert(not run())
ring.base=1;cue.margin=0;assert(not run())
cue.margin=6;plan.working=false;assert(not run())
""")
