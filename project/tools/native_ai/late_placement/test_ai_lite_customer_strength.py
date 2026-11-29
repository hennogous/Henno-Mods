"""Exercise the stock Lua site grade with the same transaction and edge inputs as a game."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class CustomerStrength(unittest.TestCase):
    def setUp(self):
        self.vm=LuaRuntime()
        self.vm.execute("""
            local function rows(t)return function()
                local n=0;return function()n=n+1;return t[n] end end end
            local host={Index=6,DistrictType='H'};local quarter={Index=36}
            local building={Index=12,PrereqDistrict='Q'};local buyer={Index=18,PrereqDistrict='H'}
            local edge={YieldChangeId='CSC_AI_CUSTOMER_Q',DistrictType='H'}
            GameInfo={CSC_QuarterFlowBuildings=rows({{BuildingType='P',Stage=2}}),
              CSC_BuildingTransactions=rows({{SourceBuildingType='P',PartnerBuildingType='B',SpatialRule='ADJACENT_OWNED'}}),
              Buildings={P=building,B=buyer},Districts={Q=quarter,H=host},
              District_Adjacencies=rows({edge}),
              Adjacency_YieldChanges={[edge.YieldChangeId]={AdjacentDistrict='Q',YieldChange=1}}}
            base=1;spec=0;sellerLocation=7;queued=nil;down=false;owner=1;copies=1;other=false
            servicePolicy={};replacements={};profiles={[36]={district=quarter}}
            local function cityCoord()return 7 end
            local q={GetIndex=cityCoord,GetX=cityCoord,GetY=cityCoord,GetOwner=function()return owner end,
                     GetDistrictType=function()return 36 end}
            local d={GetX=cityCoord,GetY=cityCoord,IsPillaged=function()return false end,IsComplete=function()return true end}
            local buildings={HasBuilding=function()return sellerLocation~=nil end,
               IsPillaged=function()return down end,GetBuildingLocation=function()return sellerLocation end}
            city={GetDistricts=function()return {GetDistrict=function()return d end} end,
                  GetID=function()return 100 end,GetBuildings=function()return buildings end}
            Cities={GetPlotPurchaseCity=function()return city end}
            ExposedMembers={CSC_Adjacency={GetEconomyCityNumber=function()return queued end}}
            PlayersVisibility={[1]={IsRevealed=function()return true end}}
            Map={GetAdjacentPlot=function(x,y,i)if x==1 and i<copies then return q end end}
            function inspectRing()return {baseWorking=base,specWorking=spec} end
            function canSiteHost(site,...)return site.plot:CanHaveDistrict(...)end
            function candidate(x)return {geometry={clues={RIVER=1}},
              plot={GetX=function()return x end,GetY=function()return 1 end,CanHaveDistrict=function()return true end}} end
            Players={[1]={}}
            function customerCue()return priorClue end
            function servicePolicy.review()end
            function servicePolicy.wantDistrict(_,_,_,item)demand=item end
            function standingDemand(priority)
              local site=candidate(1);site.index=9;site.legal={[6]=legal}
              local snapshot={candidates={site}}
              demand=nil
              customerCue(city,1,host,{[9]=priority},snapshot)
              servicePolicy.review(city,nil,1,55,snapshot,{})
              return demand
            end
            function decide()
              local sites={candidate(1)};if other then table.insert(sites,candidate(2)) end
              return servicePolicy.customerStrength({host='H',clue='RIVER'},city,1,{candidates=sites})
            end
        """)
        source=Path(__file__).with_name('ai_lite_customer_strength.lua').read_text()
        self.vm.execute(source)

    def test_operating_or_queued_exact_producer(self):
        for state,expected in [('sellerLocation=7',3),('sellerLocation=99',1),('sellerLocation=nil;queued=12',3),
                               ('base=0',1),('base=1;owner=2',1)]:
            self.vm.execute(state)
            self.assertEqual(self.vm.globals().decide(),expected)

    def test_cap_and_multiple_matching_footprints(self):
        for state,expected in [('copies=2',2),('copies=3',1),('copies=4',0),
                               ('copies=1;other=true',1),('other=false;down=true',1)]:
            self.vm.execute(state)
            self.assertEqual(self.vm.globals().decide(),expected)

    def test_standing_edge_can_request_type_without_new_placement_clue(self):
        self.vm.execute('legal=true;copies=4')
        demand=self.vm.globals().standingDemand
        self.assertEqual(demand(5),'H')  # The standing edges already exhaust the spatial bonus cap.
        self.assertIsNone(demand(2))    # A prospective Quarter has no trading seller yet.
        for state in ('priorClue={priority=6}', 'priorClue=nil;legal=false', 'legal=true;base=0',
                      'base=1;down=true','down=false;owner=2'):
            self.vm.execute(state)
            self.assertIsNone(demand(5))
