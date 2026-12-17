"""Exercise district forecasts separately from ordinary building production."""
import unittest
from lupa.lua51 import LuaRuntime

from test_lite_lifecycle import section


class FutureBuyer(unittest.TestCase):
    def test_existing_sale_needs_actual_partner_and_is_cached_for_one_pass(self):
        # A unique Market inherits the sale. An unlocked parent can still
        # earn an ordinary forecast, but cannot repay the terrain gap itself.
        LuaRuntime().execute("""
            local workshop=0
            local ordinaryYields={'YIELD_GOLD','YIELD_FOOD','YIELD_PRODUCTION'}
            local buyer={Index=8,BuildingType='CUSTOM_MARKET'}
            local producer={Index=7,BuildingType='SELLER'}
            local inputs={{TransactionId='SALE',SourceBuildingType='SELLER',PartnerBuildingType='MARKET',
                SpatialRule='ADJACENT_OWNED',QuantityKind='PARTNER_POPULATION',QuantityAmount=0.101}}
            local function records(rows)
                return function()
                    local i=0
                    return function() i=i+1;return rows[i] end
                end
            end
            local GameInfo={Buildings={SELLER=producer,MARKET={Index=4},CUSTOM_MARKET=buyer},
                CSC_BuildingTransactions=records(inputs),
                BuildingReplaces=records({{ReplacesBuildingType='MARKET',CivUniqueBuildingType='CUSTOM_MARKET'}}),
                CSC_BuildingTransactionYields=records({
                    {TransactionId='SALE',YieldType='YIELD_GOLD',AmountPerUnit=1},
                    {TransactionId='SALE',YieldType='YIELD_PRODUCTION',AmountPerUnit=1},
                    {TransactionId='SALE',YieldType='YIELD_FOOD',AmountPerUnit=1}})}
            local servicePolicy={nativeBuyer=function()return true end}
        """ + section('    local sellers,baseBuilding=', '    -- Only a mapped transaction') + """
            local link={sale=trades(7,8),seller=producer,buyer=buyer,stage=3,paired=true,
                service=true,parents={{BuildingType='FIRST_STEP'}}}
            local calls,active,unlocked=0,true,true
            local replacements,Players={},{}
            local byHost={[9]={[6]={link}}}
            local plan={source=5,seller=2,step='customer',quarter=6,working=true,ready=true}
            local snapshot={links={[9]={[12]=plan}}}
            local city={GetID=function()return 2 end,GetOwner=function()return 1 end,
                GetBuildings=function()return {}end,GetPopulation=function()return 10 end}
            local Map={GetPlotByIndex=function()return {} end}
            local Cities={GetPlotPurchaseCity=function()return city end}
            local function operating()calls=calls+1;return active end
            local function producerUnlocked(_,_,_,b)return b~=buyer or unlocked end
        """ + section('    local function futureBuyer(', '    function servicePolicy.finishBuildings(') + """
            local function test(target)
                target=target or {ready=true,site={index=12,plot={GetImprovementType=function()return 2 end}}}
                local ok=servicePolicy.saleCoversGap(city,1,{Index=9},snapshot,target,{owned=true},
                    {YIELD_GOLD=1,YIELD_FOOD=0,YIELD_PRODUCTION=0},
                    {YIELD_GOLD=2,YIELD_FOOD=0,YIELD_PRODUCTION=0})
                return ok,target
            end
            local ok,target=test()
            assert(ok and test(target) and calls==1)
            plan.queuedSeller=7;assert(not test());plan.queuedSeller=nil
            plan.seller=3;assert(not test());plan.seller=2
            active=false;assert(not test());active=true
            unlocked=false;assert(not test());unlocked=true
            plan.working=false;assert(not test())
        """)

    def test_exact_queue_head_requires_current_supply(self):
        LuaRuntime().execute("""
            local ring={baseWorking=1,specWorking=0}
            local function inspectRing()return ring end
            local district={IsComplete=function()return true end,IsPillaged=function()return false end,
                GetX=function()return 1 end,GetY=function()return 2 end}
            local built=false
            local stock={HasBuilding=function(_,id)return id==8 and built end,
                IsPillaged=function()return false end,GetBuildingLocation=function()return 10 end}
            local city={GetDistricts=function()return {GetDistrict=function()return district end} end,
                GetBuildings=function()return stock end,GetID=function()return 4 end}
            local Cities={GetPlotPurchaseCity=function()return city end}
            local queue=9
            local ExposedMembers={CSC_Adjacency={GetEconomyCityNumber=function()return queue end}}
        """ + section('local function readySeller(', 'local function siteAllowance(') + """
            district.GetIndex=function()return 10 end
            local function read()
                return readySeller(district,{district={Index=1}},2,{}, {[8]=2,[9]=4})
            end
            assert(not read())
            ring.specWorking=1
            local ready,which=read()
            assert(ready and which==9)
            queue=15;assert(not read())
            built=true
            ready,which=read()
            assert(ready and not which)
            queue=9
            ready,which=read()
            assert(ready and which==9)
            ring.baseWorking=0;assert(not read())
        """)

    def test_only_the_delivered_safe_site_with_working_partner_earns_a_forecast(self):
        LuaRuntime().execute("""
            local servicePolicy={nativeBuyer=function(_,b)return not b.foreign end}
            local buyer={BuildingType='CUSTOMER'}
            local parent={BuildingType='FIRST_STEP'}
            local link={paired=true,service=true,stage=3,buyer=buyer,seller={Index=17},parents={parent}}
            local replacements={[9]=4}
            local byHost={[4]={[8]={link}}}
            local plan={step='customer',ready=true,working=true,source=11,quarter=8}
            local site={host=9,plot=12,admitted=true,confident=true}
            local snapshot={actualCustomer=site,links={[9]={[12]=plan}}}
            local queue
            local center={GetProperty=function()return queue end}
            local Map={GetPlotByIndex=function()return {} end,GetPlot=function()return center end}
            local city={GetX=function()return 1 end,GetY=function()return 2 end}
            local source={GetOwner=function()return 3 end,GetBuildings=function()return {} end}
            local Cities={GetPlotPurchaseCity=function()return source end}
            local Players={[3]={}}
            local function producerUnlocked(_,_,_,b)return not b.locked end
            local up=true
            local function operating()return up end
            local result
            local function publish(_,_,a,b,closeA,closeB)result={a,b,closeA,closeB} end
        """ + section('    local function futureBuyer(', '    function servicePolicy.clearBuildings(city,center)') + """
            local function run()servicePolicy.finishBuildings(city,3,101,snapshot);return result end
            assert(run()[1]=='CUSTOMER' and not result[3])
            up=false;assert(not run()[1])
            plan.queuedSeller=18;assert(not run()[1])
            plan.queuedSeller=17;assert(run()[1]=='CUSTOMER')
            link.stage=4;assert(not run()[1])
            plan.specialty=true;assert(run()[1]=='CUSTOMER')
            plan.queuedSeller=nil;assert(not run()[1])
            link.stage=3;up=true
            site.plot=14;assert(not run()[1]);site.plot=12
            site.admitted=false;assert(not run()[1]);site.admitted=true
            site.confident=false;assert(not run()[1]);site.confident=true
            snapshot.actualCustomer=nil;assert(not run()[1]);snapshot.actualCustomer=site
            plan.working=false;assert(not run()[1]);plan.working=true
            plan.step='layout';assert(not run()[1]);plan.step='customer'
            link.service=false;assert(not run()[1]);link.service=true
            buyer.locked=true;assert(run()[1]=='FIRST_STEP')
            parent.foreign=true;assert(not run()[1]);buyer.locked=false
            snapshot.firstBuilding={name='REPAIR',band=4}
            assert(run()[1]=='REPAIR' and result[2]=='CUSTOMER' and result[3] and not result[4])
            queue='PREPARED';assert(not run()[2]);queue=nil
            snapshot.secondBuilding={name='SECOND',band=3}
            assert(run()[2]=='SECOND')
        """)

    def test_actual_civilization_replacement_only(self):
        LuaRuntime().execute("""
            local servicePolicy={}
            local availableByPlayer={[1]={traits={TRAIT=true}},[2]={traits={}}}
            local parent={BuildingType='GENERIC'}
            local child={BuildingType='SPECIAL',TraitType='TRAIT'}
            local GameInfo={Buildings={SPECIAL=child},BuildingReplaces=function()
                local done=false
                return function()
                    if not done then done=true;return {CivUniqueBuildingType='SPECIAL',ReplacesBuildingType='GENERIC'} end
                end
            end}
        """ + section('function servicePolicy.nativeBuyer(', 'function servicePolicy.missingDistrict(') + """
            assert(servicePolicy.nativeBuyer(1,child) and not servicePolicy.nativeBuyer(1,parent))
            assert(servicePolicy.nativeBuyer(2,parent) and not servicePolicy.nativeBuyer(2,child))
        """)
