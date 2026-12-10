"""Exercise native strategy demand and the single-unit customer cue on a city ring."""
from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime


class ServiceInvestments(unittest.TestCase):
    def setUp(self):
        self.lua=LuaRuntime()
        self.lua.execute("""
        function rows(entries)
            return function()
                local i=0;return function()i=i+1;return entries[i]end
            end
        end
        function props(t)
            t.values={};t.GetProperty=function(s,k)return s.values[k] end
            t.SetProperty=function(s,k,v)s.values[k]=v end;return t
        end
        function plot(i,res,d)
            return {GetIndex=function()return i end, GetOwner=function()return 1 end,
                GetX=function()return i end, GetY=function()return 0 end,
                GetResourceType=function()return res end,GetDistrictType=function()return d end,
                GetImprovementType=function()return improving and 1 or -1 end,
                IsImprovementPillaged=function()return pillaged end,
                CanHaveDistrict=function()return true end}
        end
        q={Index=1,DistrictType='DISTRICT_CSC_TEST_QUARTER'}
        h={Index=2,DistrictType='HARBOR',Hash=22}
        b={Index=3,BuildingType='MILL',Hash=33}
        profile={district=q,resources={[1]=true},specialty={},customers={[2]=true}};profiles={[1]=profile}
        local id='CSC_AI_CUSTOMER_HINT_HARBOR__RIVER'
        GameInfo={Districts={DISTRICT_CSC_TEST_QUARTER=q,HARBOR=h,[2]=h},Buildings={MILL=b},
            Units={UNIT_BUILDER={Index=6}},Resources={GRAIN={Index=1}},Improvements={FARM={Index=1},[1]={Index=1}},
            CSC_AI_LightSupply=rows({{QuarterKey='TEST',ResourceType='GRAIN',ImprovementType='FARM'}}),
            Modifiers=rows({{ModifierId=id}}),DistrictReplaces=rows({}),
            CSC_AI_LightInvestments=rows({{QuarterKey='TEST',Stage=2,Role='producer',BuildingType='MILL',DistrictType=q.DistrictType}}),
            District_Adjacencies=rows({{DistrictType='HARBOR',YieldChangeId='CSC_AI_CUSTOMER_edge'}}),
            Adjacency_YieldChanges={CSC_AI_CUSTOMER_edge={AdjacentDistrict=q.DistrictType}}}
        DB={MakeHash=function()return 98 end};now=10;Game=props({GetCurrentGameTurn=function()return now end})
        Game:SetProperty('CSC_AI_OriginalHuman_1',0)
        callbacks={};GameEvents=setmetatable({},{__index=function(_,k)return {Add=function(cb)callbacks[k]=cb end} end})
        GameConfiguration={IsAnyMultiplayer=function()return multi end,IsHotseat=function()return false end}
        ExposedMembers={CSC_Adjacency={CanProduceItem=function()return true end}}
        localPlayer=props({GetID=function() return 1 end,IsHuman=function()return false end,
            GetUnits=function()return {Members=function()return function()end end}end});Players={[1]=localPlayer}
        PlayersVisibility={[1]={IsRevealed=function()return true end}}
        site=plot(10,-1,1); land=plot(11,1,-1); water=plot(12,-1,-1)
        Map={GetAdjacentPlot=function(x,y,i) if i==0 then return land elseif i==1 then return water end end,
            GetPlot=function()return site end,GetPlotByIndex=function()return site end}
        visibleResource=function(_,r)return r>=0 end
        ImprovementBuilder={CanHaveImprovement=function()return true end}
        local ds={GetDistrict=function()return site end,HasDistrict=function()return false end}
        city=props({GetID=function()return 9 end,GetDistricts=function()return ds end,
            GetBuildQueue=function()return {CanProduce=function()return true end}end,
            GetBuildings=function()return {HasBuilding=function()return false end}end,
            AttachModifierByID=function()end})
        center=props({});s={visibleResources={},frontier={},coastalFrontier={},candidates={
            {plot=water,index=12,geometry={known=true,clues={RIVER=1}}}}}
        """)
        # The game loads both eligibility caches in this Lua scope before
        # the investment module. Exercise that exact code in the fixture.
        sites = Path(__file__).with_name('city_material_cue_sites.lua').read_text()
        helpers = sites[sites.index('local function canSiteHost'):sites.index('for row in GameInfo.CSC_QuarterCustomerBuildings')]
        self.lua.execute(helpers+Path(__file__).with_name('service_investments.lua').read_text())
        self.lua.execute("servicePolicy.isSinglePlayer=function()return not multi end")

    def test_supplier_and_cue_lifecycle(self):
        self.lua.execute("""
        servicePolicy.review(city,center,1,now,s,{})
        assert(callbacks.CSC_AI_WANT_UNIT_BUILDER(1));assert(not callbacks.CSC_AI_WANT_MILL(1))
        local id='CSC_AI_CUSTOMER_HINT_HARBOR__RIVER'
        assert(center:GetProperty(id)==1)
        -- A frontier rival with the same river signature withdraws the hint.
        s.coastalFrontier={{plot=water,index=22,geometry={known=true,clues={RIVER=1}}}}
        now=22;improving=true;servicePolicy.review(city,center,1,now,s,{})
        assert(not callbacks.CSC_AI_WANT_UNIT_BUILDER(1));assert(callbacks.CSC_AI_WANT_MILL(1))
        assert(center:GetProperty(id)==0)
        now=34;pillaged=true;servicePolicy.review(city,center,1,now,s,{})
        assert(callbacks.CSC_AI_WANT_UNIT_BUILDER(1));assert(not callbacks.CSC_AI_WANT_MILL(1))
        multi=true;assert(not callbacks.CSC_AI_WANT_UNIT_BUILDER(1))
        """)

    def test_no_worker_request_for_locked_improvement(self):
        self.lua.execute("""
        ImprovementBuilder.CanHaveImprovement=function()return false end
        servicePolicy.review(city,center,1,now,s,{})
        assert(not callbacks.CSC_AI_WANT_UNIT_BUILDER(1))
        """)
