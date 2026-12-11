import unittest
from pathlib import Path

from lupa.lua51 import LuaRuntime


class WorkshopCustomerChoice(unittest.TestCase):
    def test_scoring_and_return_values_survive_observation(self):
        source=Path(__file__).with_name('observe_workshop_customer_choice.lua').read_text(encoding='utf8')
        LuaRuntime().execute("""
            local observedOwner,observedCity=1,7
            local events={}
            local function print(key,...) events[key]=(events[key] or 0)+1 end
            local player={GetID=function()return 1 end}
            local city={GetID=function()return 7 end}
            local other={GetID=function()return 8 end}
            local row={DistrictType='HUB'}
            local typeCalls,siteCalls=0,0
            local function typeScore()typeCalls=typeCalls+1;return 5 end
            local function tileScore()siteCalls=siteCalls+1;return 14,2,nil,0,nil,1,0 end
            local planner={TypeScore=typeScore,TileScore=tileScore}
            local RH_DPL=planner
            local function sampledCity(p,c,ctx)
                assert(planner.TypeScore(ctx,row,{})==5)
                local score,adj,aux,extra,tags,cluster,work=planner.TileScore(p,c,ctx,{},row,{index=19})
                assert(score==14 and adj==2 and aux==nil and extra==0 and tags==nil and cluster==1 and work==0)
                if ctx.fail then error('original failure') end
                return nil,3,nil
            end
            planner.City=sampledCity
        """ + source + """
            local function check(...) assert(select('#',...)==3 and select(2,...)==3) end
            check(planner.City(player,other,{},11))
            assert(events.CSC_WORKSHOP_CUSTOMER_PASS==nil)
            check(planner.City(player,city,{},11))
            local ok,err=pcall(planner.City,player,city,{fail=true},12)
            assert(not ok and string.find(err,'original failure'))
            assert(planner.TypeScore==typeScore and planner.TileScore==tileScore)
            assert(typeCalls==3 and siteCalls==3 and events.CSC_WORKSHOP_CUSTOMER_PASS==2)
            assert(events.CSC_WORKSHOP_CUSTOMER_TYPE==2 and events.CSC_WORKSHOP_CUSTOMER_SITE==2)
        """)
