"""Replay-only coverage for matching material sites across several cities."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime

from lite_service_unlock_replay import site_surveys


class SiteSurvey(TestCase):
    def test_watch_is_local_to_a_player_and_city(self):
        cases = [(1,42,12,'DISTRICT_A'),(3,42,16,'DISTRICT_A')]
        prepared = site_surveys(cases,[1,3])
        self.assertEqual(len(prepared),2)
        for invalid in [cases*2, [(2,42,12,'DISTRICT_A')], [(1,42,12,"DISTRICT_A'")]]:
            with self.assertRaises(RuntimeError):
                site_surveys(invalid,[1,3])

    def test_revealed_frontier_only_in_detailed_replays(self):
        script = Path(__file__).with_name('lite_customer_site_alternatives.lua').read_text(encoding='utf8')
        for detailed,expected in [('false',1),('true',2)]:
            lua = LuaRuntime()
            result = lua.execute("""
                local pid,cid,kind,detailed=1,42,'DISTRICT_A',""" + detailed + """
                local function zero() return 0 end
                local function none() return -1 end
                local function yes() return true end
                local city={GetID=function() return 42 end,GetX=zero,GetY=zero}
                local CityManager={GetCity=function()return city end}
                local Cities={GetPlotPurchaseCity=function()return city end}
                local GameInfo={Districts={DISTRICT_A={Index=1}},Resources={},Improvements={}}
                local Game={GetCurrentGameTurn=zero}
                local GameEvents={OnGameTurnStarted={Add=function(f) f() end}}
                local PlayersVisibility={[1]={IsRevealed=function(_,x) return x~=2 end}}
                local ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function()return {yields={}} end}}
                local Map={GetAdjacentPlot=function()end,GetPlotXYWithRangeCheck=function(_,_,x,y)
                    if x>=0 and x<=2 and y==0 then
                        return {GetOwner=function()return x==0 and 1 or -1 end,GetDistrictType=none,
                            GetX=function()return x end,GetY=zero,IsImpassable=function()return false end,
                            GetIndex=function()return x end,CanHaveDistrict=yes,IsRiver=yes,
                            GetImprovementType=none,GetResourceType=none,GetAppeal=function()return x-1 end}
                    end
                end}
                local count,appeals=0,0
                local function print(id,turn,p,c,k,i,details)
                    if id=='CSC_ALTERNATIVES_FAULT' then error(p) end
                    if id=='CSC_CUSTOMER_APPEAL' then
                        assert(detailed and i~=2 and details==i-1)
                        appeals=appeals+1
                    end
                    if id=='CSC_CUSTOMER_ALTERNATIVE' then
                        assert(p==1 and c==42 and i~=2)
                        if detailed then assert(details:find('|true|',1,true)) end
                        count=count+1
                    end
                end
            """ + script + "\nreturn count,appeals")
            self.assertEqual(result,(expected,2 if detailed=='true' else 0))
