"""An operating buyer and supplier should raise only the next legal producer."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime


HERE = Path(__file__).parent


class ProducerTrial(unittest.TestCase):
    def test_two_quarters_can_offer_distinct_sellers_in_either_review_order(self):
        vm=LuaRuntime()
        vm.execute("""
            servicePolicy={
                advanceChain=function(_,_,_,profile,_,_,s) s.readyProducer=profile end,
                readyBuyer=function(_,_,s) s.readyProducer=s.buyer end,
                review=function()end,clear=function()end}
            local function offer(name,merit) return {building=name,merit=merit} end
            bakery=offer('Bakery',7); tailor=offer('Tailor',7)
            granary=offer('Granary',8); prerequisite=offer('Mill',-2)
            function check(producers,buyer,primary,second)
                local s={buyer=buyer}
                for _,item in ipairs(producers) do servicePolicy.advanceChain(nil,nil,150,item,nil,nil,s) end
                servicePolicy.readyBuyer(nil,nil,s)
                assert(s.readyProducer.building==primary and s.secondaryBuilding==second)
            end
        """)
        vm.execute((HERE/'ai_lite_rhai5_second_building.lua').read_text())
        vm.execute("""
            check({bakery,tailor},nil,'Bakery','Tailor')
            check({tailor,bakery},nil,'Bakery','Tailor')
            check({tailor,bakery},granary,'Granary','Bakery')
            check({tailor,prerequisite},nil,'Tailor',nil)
            check({bakery,bakery},nil,'Bakery',nil)
        """)

    def test_second_exchange_can_switch_slots_and_lose_its_supplier(self):
        vm = LuaRuntime()
        vm.execute("""
            GameInfo={CSC_BuildingTransactions=function()return function()end end,
                BuildingReplaces=function()return function()end end}
            local properties,bindings,attached={},{},{}
            center={GetIndex=function()return 9 end,GetOwner=function()return 4 end,GetProperty=function(_,k)return properties[k] end,
                SetProperty=function(_,k,v)properties[k]=v end}
            city={GetProperty=function(_,k)return bindings[k] end,SetProperty=function(_,k,v)bindings[k]=v end,
                AttachModifierByID=function(_,k)assert(not attached[k]);attached[k]=true end}
            Map={GetPlotByIndex=function(i)assert(i==9);return center end}
            Game={GetCurrentGameTurn=function()return 160 end}
            servicePolicy={cityBuildingValue=true,advanceChain=function()end,clear=function()end,
                review=function(_,_,_,_,snapshot)snapshot.readyProducer=producer end,
                readyBuyer=function(_,_,snapshot)snapshot.readyProducer=buyer end}
            function check(first,second)
                servicePolicy.review(city,center,4,160,{}, {})
                assert(properties.CSC_AI_LITE_READY_BUILDING==first)
                assert(properties.CSC_AI_LITE_SECOND_READY_BUILDING==second)
                for _,name in ipairs({'Tailor','Granary','Mill'}) do
                    assert((properties['CSC_AI_READY_'..name]==1)==(name==first or name==second))
                end
            end
        """)
        # The assembled mod puts both modules in the same lexical scope.
        vm.execute((HERE/'ai_lite_producer_value.lua').read_text()+'\n'+
                   (HERE/'ai_lite_rhai5_second_building.lua').read_text())
        vm.execute("""
            producer={merit=7,building='Tailor',plot=18}
            buyer={merit=8,building='Granary',plot=9}
            check('Granary','Tailor');check('Granary','Tailor')
            buyer=nil;check('Tailor',nil)
            buyer={merit=8,building='Granary',plot=9};check('Granary','Tailor')
            producer=nil;check('Granary',nil)
            producer={merit=-2,building='Mill',plot=18};check('Granary',nil)
            producer={merit=8,building='Mill',plot=18};check('Granary','Mill')
            servicePolicy.clear(city,center)
            assert(center:GetProperty('CSC_AI_READY_Mill')==0 and center:GetProperty('CSC_AI_READY_Granary')==0)
            producer=nil;buyer=nil;check(nil,nil)
        """)

    def test_local_buyer_requires_a_working_supplier_and_its_actual_seller(self):
        vm = LuaRuntime()
        vm.execute("""
            local function district(kind,x)
                return {GetType=function()return kind end,GetX=function()return x end,GetY=function()return 0 end,
                    IsComplete=function()return true end,IsPillaged=function()return false end}
            end
            local host=district(12,20);local quarter=district(7,21)
            quarter.GetOwner=function()return 1 end;quarter.GetDistrictType=function()return 7 end
            quarter.GetIndex=function()return 21 end;host.GetIndex=function()return 20 end
            local buyer={Index=3,Hash=33,BuildingType='UniqueBuyer'}
            investments={[7]={{role='customer',stage=2,host=8,building=buyer},
                {role='producer',stage=2,building={Index=9}},{role='producer',stage=2,building={Index=10}}}}
            sellerForBuyer={[2]={[9]=true}};baseBuilding={[3]=2};replacements={[12]=8}
            profiles={[7]={}};servicePolicy={};ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            owned={[10]=true};working=1;sourceOwner=1;hostBuilt=false
            local source={GetOwner=function()return sourceOwner end,
                GetDistricts=function()return {GetDistrict=function()return quarter end}end,
                GetBuildings=function()return {HasBuilding=function(_,i)return owned[i] end,
                    IsPillaged=function()return false end,GetBuildingLocation=function()return 21 end} end}
            Cities={GetPlotPurchaseCity=function()return source end}
            Map={GetAdjacentPlot=function(x,y,i) if i==1 then return quarter end end,GetPlot=function()return host end}
            hostCity={GetID=function()return 77 end,GetDistricts=function()
                return {GetNumDistricts=function()return 1 end,
                    GetDistrictByIndex=function(_,i)assert(i==0);return host end} end,
                GetBuildings=function()return {HasBuilding=function()return hostBuilt end} end}
            canCityProduce=function(_,_,pid,cid,hash)assert(pid==1 and cid==77 and hash==33);return true end
            inspectRing=function()return {baseWorking=working}end
            function choice()local s={};servicePolicy.readyBuyer(hostCity,1,s);return s.readyProducer end
        """)
        vm.execute((HERE/'ai_lite_city_building_value.lua').read_text())
        vm.execute("""
            assert(choice()==nil);owned[9]=true
            assert(choice().building=='UniqueBuyer' and choice().plot==20)
            sourceOwner=2;assert(choice()==nil);sourceOwner=1
            working=0;assert(choice()==nil);working=1
            hostBuilt=true;assert(choice()==nil)
        """)

    def test_retiring_a_customer_site_keeps_other_building_adjustments_active(self):
        vm = LuaRuntime()
        vm.execute("""
            local function empty() return function() end end
            GameInfo={CSC_AI_LightInvestments=empty,District_Adjacencies=empty,
                CSC_AI_LightSupply=empty,DistrictReplaces=empty,Modifiers=function()
                    local row={ModifierId='CSC_AI_CUSTOMER_HINT_TEST'}
                    return function() local current=row;row=nil;return current end
                end}
            DB={MakeHash=function()return 123 end}
            GameEvents={CSC_AI_WANT_UNIT_BUILDER={Add=function() end}}
            profiles={}
            marker={CSC_AI_LIGHT_CUSTOMER_HASH=123,CSC_AI_CUSTOMER_HINT_TEST=1,producerActive=true}
            center={GetProperty=function(_,k)return marker[k] end,
                SetProperty=function(_,k,v)marker[k]=v end}
        """)
        vm.execute((HERE/'service_investments.lua').read_text())
        vm.execute("""
            local prior=servicePolicy.clear
            servicePolicy.clear=function(city,tile)
                prior(city,tile)
                marker.producerActive=false
            end
            servicePolicy.review({},center,1,10,{}, {})
            assert(marker.CSC_AI_LIGHT_CUSTOMER_HASH==nil and marker.CSC_AI_CUSTOMER_HINT_TEST==0)
            assert(marker.producerActive)
            servicePolicy.clear({},center)
            assert(not marker.producerActive)
        """)

    def test_sql_uses_an_independent_missing_building_gate(self):
        db = sqlite3.connect(':memory:')
        db.executescript("""
            CREATE TABLE CSC_AI_LightInvestments(BuildingType, DistrictType, Role, Stage);
            INSERT INTO CSC_AI_LightInvestments VALUES ('P','Q','producer',2),('C','D','customer',2),('S','Q','producer',4);
            CREATE TABLE Requirements(RequirementId,RequirementType,Inverse);
            CREATE TABLE RequirementArguments(RequirementId,Name,Value);
            CREATE TABLE RequirementSets(RequirementSetId,RequirementSetType);
            CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
            CREATE TABLE Modifiers(ModifierId,ModifierType,OwnerRequirementSetId);
            CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            CREATE TABLE DistrictModifiers(DistrictType,ModifierId);
        """)
        db.executescript((HERE/'ai_lite_producer_value.sql').read_text())
        self.assertEqual(db.execute('SELECT * FROM DistrictModifiers').fetchall(), [('Q','CSC_AI_READY_P')])
        gates = db.execute("""SELECT RequirementType,Inverse FROM RequirementSetRequirements
            JOIN Requirements USING(RequirementId) WHERE RequirementSetId='CSC_AI_READY_P'""").fetchall()
        self.assertCountEqual(gates,[('REQUIREMENT_CITY_HAS_BUILDING',1),
            ('REQUIREMENT_PLAYER_IS_HUMAN',1),('REQUIREMENT_PLOT_PROPERTY_MATCHES',0)])
        self.assertEqual(dict(db.execute('SELECT Name,Value FROM ModifierArguments')),
                         dict(BuildingType='P', YieldType='YIELD_CSC_AI_PLACEMENT', Amount='4'))
        db.execute('DELETE FROM DistrictModifiers')
        for table in ('Requirements','RequirementArguments','RequirementSets','RequirementSetRequirements','Modifiers','ModifierArguments'):
            db.execute(f'DELETE FROM {table}')
        db.executescript('CREATE TEMP TABLE CSC_AI_LiteCityBuildingTrial(Enabled); INSERT INTO CSC_AI_LiteCityBuildingTrial VALUES(1);')
        db.executescript((HERE/'ai_lite_producer_value.sql').read_text())
        self.assertFalse(db.execute('SELECT * FROM DistrictModifiers').fetchall())
        self.assertEqual({r[0] for r in db.execute('SELECT ModifierId FROM Modifiers')},{'CSC_AI_READY_P','CSC_AI_READY_C'})

    def test_review_follows_the_next_legal_producer_and_clears_on_loss(self):
        vm = LuaRuntime()
        vm.execute("""
            local function plot(index,kind)
                local props={}
                return {GetProperty=function(_,k)return props[k]end,SetProperty=function(_,k,v)props[k]=v end,
                    GetIndex=function()return index end,GetX=function()return index end,GetY=function()return 0 end,
                    GetOwner=function()return 1 end,GetDistrictType=function()return kind end}
            end
            center=plot(9,0);quarter=plot(42,7);host=plot(43,8)
            local function district(x)
                return {IsComplete=function()return true end,IsPillaged=function()return false end,
                    GetX=function()return x end,GetY=function()return 0 end}
            end
            source=district(42); local hostDistrict=district(43)
            owned={[3]=true};locations={[3]=43};legal={[1]=true}
            local buildings={HasBuilding=function(_,i)return owned[i] or false end,
                GetBuildingLocation=function(_,i)return locations[i] end,IsPillaged=function()return false end}
            local function city(id)
                return {GetBuildings=function()return buildings end,GetID=function()return id end,
                    GetDistricts=function()return {GetDistrict=function()return hostDistrict end}end,
                    GetOwner=function()return 1 end}
            end
            home=city(11); buyerCity=city(12)
            Cities={GetPlotPurchaseCity=function()return buyerCity end}
            Map={GetPlot=function()return quarter end,GetPlotByIndex=function(i)assert(i==42);return quarter end}
            Game={GetCurrentGameTurn=function()return 64 end}
            ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            canCityProduce=function(_,_,p,c,i)assert(p==1 and c==11);return legal[i] end
            local function row(role,stage,ix,name)
                return {role=role,stage=stage,host=8,building={BuildingType=name,Index=ix,Hash=ix}}
            end
            -- A same-stage producer with an earlier name must never win
            -- merely because it shares the stage of an actual customer.
            legal[4]=true
            investments={[7]={row('producer',2,1,'Workshop'),row('producer',3,2,'Tailor'),
                row('customer',3,3,'UniqueTemple'),row('producer',3,4,'AnotherSeller')}}
            GameInfo={Buildings={Tailor={Index=2},UniqueTemple={Index=3},Temple={Index=5}},
                CSC_BuildingTransactions=function()
                    local i=0;return function() i=i+1;if i==1 then
                        return {SpatialRule='ADJACENT_OWNED',SourceBuildingType='Tailor',PartnerBuildingType='Temple'} end end end,
                BuildingReplaces=function()
                    local i=0;return function() i=i+1;if i==1 then
                        return {CivUniqueBuildingType='UniqueTemple',ReplacesBuildingType='Temple'} end end end}
            replacements={};prerequisites={[2]={1}}
            ring={baseWorking=1,hosts={host}}
            profile={district={Index=7}}
            player={GetID=function()return 1 end}
            servicePolicy={advanceChain=function()end,clear=function()end,
                review=function(_,_,_,t,s)servicePolicy.advanceChain(home,player,t,profile,ring,source,s)end}
            function check(building)
                servicePolicy.review(home,center,1,64,{}, {})
                assert(center:GetProperty('CSC_AI_LITE_READY_BUILDING')==building)
            end
        """)
        vm.execute((HERE/'ai_lite_producer_value.lua').read_text())
        vm.execute("""
            check('Workshop')
            ring.baseWorking=0;check(nil);assert(quarter:GetProperty('CSC_AI_READY_Workshop')==0)
            ring.baseWorking=1;locations[3]=123;check(nil)
            locations[3]=43;check('Workshop')
            owned[1]=true;legal[1]=false;legal[2]=true;check('Tailor')
            assert(quarter:GetProperty('CSC_AI_READY_Workshop')==0)
            servicePolicy.clear(home,center);assert(quarter:GetProperty('CSC_AI_READY_Tailor')==0)
            owned[2]=true;check(nil)
            -- The city-local variant attaches on real demand and reuses its
            -- existing modifier after a lost supplier becomes available again.
            servicePolicy.cityBuildingValue=true;owned[2]=nil
            Map.GetPlotByIndex=function(i)if i==9 then return center end;return quarter end
            home.GetProperty=center.GetProperty;home.SetProperty=center.SetProperty
            local n=0
            home.AttachModifierByID=function(_,k)assert(k=='CSC_AI_READY_Tailor');n=n+1 end
            check('Tailor');check('Tailor');assert(n==1 and center:GetProperty('CSC_AI_READY_Tailor')==1)
            ring.baseWorking=0;check(nil);assert(center:GetProperty('CSC_AI_READY_Tailor')==0)
            ring.baseWorking=1;check('Tailor');assert(n==1)
        """)
