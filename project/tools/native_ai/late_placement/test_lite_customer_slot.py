"""Exercise the actual candidate city review and its native property writer boundary."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lupa.lua51 import LuaRuntime

from lite_customer_slot_replay import candidate_lua
from test_lite_lifecycle import LUA
from vocabulary_outcomes import read as placement_results


MODULE = Path(__file__).with_name('lite_customer_slot.lua').read_text(encoding='utf8')
SOURCE = candidate_lua(LUA.encode()).decode()
REVIEW = SOURCE[SOURCE.index('local function reviewCity('):SOURCE.index('-- Later-era starts')]


class CustomerSlot(unittest.TestCase):
    def test_conflicting_exchange_is_withdrawn_before_a_workshop_choice(self):
        quarter='DISTRICT_CSC_TAILORS_QUARTER'
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/'source.json').write_text('{"original_ai":[4],"map_signature":[74,46]}')
            (path/'Lua.log').write_text(
                f'CSC_VOCAB_SITE\t113\t4\t7\tCITY\t{quarter}\t2424\t12\t12\tfalse\tP_RIVER\t-1\n'
                f'CSC_LITE_EXCHANGE_WITHHELD\t113\t4\t7\t{quarter}\t2424\n'
                f'RH_m028: K243 T118 P4 CITY {quarter}~00c~56,32~1ig~3/3\n')
            (path/'AI_CityBuild.csv').write_text(f'118,4,CITY,x,x,SUBMITTED,x,x,{quarter},500\n')
            report=placement_results(path)
        self.assertEqual(report['reviews'],0)
        self.assertEqual(report['positive_offer_placement_choices'],{})
        deferred,=report['deferred_quarter_proposals']
        self.assertTrue(deferred['withheld_for_exchange'])
        self.assertEqual(deferred['bids'],[])

    def test_deferred_proposal_is_excluded_from_actual_offers_and_wins(self):
        quarter='DISTRICT_CSC_TAILORS_QUARTER'
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/'source.json').write_text('{"original_ai":[4],"map_signature":[74,46]}')
            (path/'Lua.log').write_text(
                'CSC_LIGHT_CUSTOMER_REVIEW\t113\t4\t7\t2\t0\t-\n'*2+
                'CSC_LITE_CUSTOMER_INVESTMENT\t113\t4\t7\tDISTRICT_COMMERCIAL_HUB\t2425\tprepared\tworking_supply\n'
                f'CSC_VOCAB_SITE\t113\t4\t7\tCITY\t{quarter}\t2424\t12\t12\tfalse\tP_RIVER\t-1\n'
                f'CSC_LITE_SLOT_DEFERRED\t113\t4\t7\t{quarter}\t2424\tDISTRICT_COMMERCIAL_HUB\t2425\n'
                f'RH_m028: K243 T118 P4 CITY {quarter}~00c~56,32~1ig~3/3\n')
            (path/'AI_CityBuild.csv').write_text(f'118,4,CITY,x,x,SUBMITTED,x,x,{quarter},500\n')
            report=placement_results(path)
        self.assertEqual(report['reviews'],0)
        self.assertEqual(report['customer_placement']['mapped'],1)
        self.assertEqual(report['customer_placement']['admitted'],0)
        self.assertEqual(report['customer_placement']['signed_prepared'],1)
        self.assertEqual(report['positive_offer_placement_choices'],{})
        deferred,=report['deferred_quarter_proposals']
        self.assertEqual(deferred['deferred_for_customer'],('DISTRICT_COMMERCIAL_HUB',2425))
        self.assertEqual(deferred['bids'],[])

    def test_entire_gameplay_chunk_compiles_in_lua_51(self):
        LuaRuntime().execute('assert(loadstring(...))', SOURCE)

    def test_every_lifted_quarter_footprint_can_preserve_the_offer(self):
        LuaRuntime().execute("""
          local partners,serviceHosts,replacements,landscape={[1]={[3]=true}},{[1]={[4]=2}},{[14]=4},{[1]={river=1,hills=1}}
        """ + MODULE + """
          local cue={rules={'P_RIVER','N_ANY_DISTRICT'},target=11}
          local p={district={Index=1}}
          local plot={GetRiverCrossingCount=function() return 0 end,IsHills=function() return false end}
          local function site(clues)
            return {plot=plot,baseCount=1,customerRank=0,geometry={clues=clues,neighbors=6,unknown=0,districts={}}}
          end
          local a,b=site({RIVER=1}),site({RIVER=1,ANY_DISTRICT=1})
          local sites={a,b}
          b.baseCount=2
          assert(marginalQuarterOffer(sites,p,cue))
          b.geometry.clues.ANY_DISTRICT=nil
          assert(not marginalQuarterOffer(sites,p,cue))
          b.baseCount=1
          for _,k in ipairs({3,14}) do
              b.geometry.districts={k}; assert(not marginalQuarterOffer(sites,p,cue))
          end
          b.geometry.districts={}; b.hasSpecialty=true; assert(not marginalQuarterOffer(sites,p,cue))
          b.hasSpecialty=false; b.customerRank=1; assert(not marginalQuarterOffer(sites,p,cue))
          b.customerRank=0; plot.IsHills=function() return true end; assert(not marginalQuarterOffer(sites,p,cue))
          plot.IsHills=function() return false end
          plot.GetRiverCrossingCount=function() return 1 end; assert(not marginalQuarterOffer(sites,p,cue))
          plot.GetRiverCrossingCount=function() return 0 end
          sites.frontierAll={site({RIVER=1,ANY_DISTRICT=1})}; assert(not marginalQuarterOffer(sites,p,cue))
          sites.frontierAll[1].geometry.clues={}; assert(marginalQuarterOffer(sites,p,cue))
          Map={GetAdjacentPlot=function(x,y,k)if k==3 then return {GetIndex=function()return 22 end} end end}
          plot.GetX=function()return 5 end; plot.GetY=function()return 8 end
          assert(not marginalQuarterOffer(sites,p,cue,{host={Index=3},target=22}))
          assert(marginalQuarterOffer(sites,p,cue,{host={Index=3},target=23}))
          assert(marginalQuarterOffer(sites,p,cue,{host={Index=99},target=22}))
          cue.rules={'P_TERRAIN_GRASS'}; sites.frontierAll[1].geometry.unknown=1
          assert(getsQuarterLift(cue,sites.frontierAll[1].geometry,true))
        """)

    def test_same_review_selects_one_writer_and_rechecks_after_state_changes(self):
        LuaRuntime().execute("""
          local partners,serviceHosts,replacements,landscape={},{[1]={[3]=2}},{},{}
          local profiles={[1]={district={Index=1}},[2]={district={Index=2,DistrictType='Q2'}}}
          local ordered={profiles[1],profiles[2]}
          local plot={GetX=function()return 1 end,GetY=function()return 1 end,GetOwner=function()return 0 end,
              GetDistrictType=function()return 1 end, IsHills=function()return false end,GetRiverCrossingCount=function()return 0 end}
          local district={IsPillaged=function()return false end,GetX=plot.GetX,GetY=plot.GetY}
          local districts={HasDistrict=function(_,ix)return ix==1 end,GetDistrict=function()return district end}
          local city={GetID=function()return 7 end,GetDistricts=function()return districts end,SetProperty=function()end}
          local Map={GetPlotByIndex=function()return plot end,GetAdjacentPlot=function(x,y,k)if k==0 then return plot end end}
          local cap={used=2,allowed=3}
          local ExposedMembers={CSC_Adjacency={GetDistrictCapacity=function()return cap end}}
          local function flag(x)return x==1 end
          local supply={baseWorking=1,specWorking=0}
          local function inspectRing()return supply end
          local function citySites()return {} end
          local function threatened()end
          local nBase=1
          local function ownedSites()return {{plot=plot,baseCount=nBase,customerRank=0,
              geometry={clues={RIVER=1},unknown=0,neighbors=6,districts={}}}} end
          local cue={target=11,rules={'P_RIVER'}}
          local pairPolicy={choose=function()return cue end}
          local best={host={Index=3,DistrictType='CUSTOMER',RequiresPopulation=1},target=12}
          local publish=true
          local servicePolicy={review=function(city,center,id,t,snapshot,plans)
              assert(plans[2]==11); if publish then snapshot.publishedCustomer=best end end}
          local writes,result=0,false
          local function update(city,center,id,profile,value)
              if profile==profiles[2] then writes=writes+1;result=value end end
          local function print()end
        """ + MODULE + REVIEW + """
          local function check(defer)
              writes=0; reviewCity(city,plot,0,45)
              assert(writes==1 and ((defer and result==nil) or (not defer and result==cue)))
          end
          check(true)
          publish=false; check(false); publish=true
          nBase=2; check(false); nBase=1
          cap.allowed=4; check(false); cap.allowed=2; check(true)
          district.IsPillaged=function()return true end; check(false)
          district.IsPillaged=function()return false end
          supply.baseWorking=0; check(false); supply.baseJob=true; check(true)
          serviceHosts[1][3]=4; check(false); supply.specJob=true; check(true)
          plot.GetOwner=function()return 2 end; check(false)
        """)
