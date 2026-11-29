"""An operating buyer and supplier should raise only the next legal producer."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime


HERE = Path(__file__).parent


class ProducerTrial(unittest.TestCase):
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
        """)
