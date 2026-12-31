"""Replay local Civ events against the unchanged whole-world evaluation.

Run with the project's lupa dependency on PYTHONPATH. Every transition
immediately checks that a second pass over every city has zero corrections
to make. No game, database or saved state required.
"""
import unittest

from lupa.lua51 import LuaRuntime

from test_parity import CODE, TESTS


def world(extra=''):
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute((TESTS / 'world.lua').read_text(encoding='utf-8'))
    lua.execute('''
        resetWorld(9,7,true)
        writes, calls = {}, 0
        for _,p in ipairs(world) do
            p.owner=0; p.district=-1; p.resource=-1; p.complete=true
            p.SetProperty=function(self,k,v)
                writes[#writes+1]=self.index..':'..k..'='..v
                self.properties[k]=v
            end
        end
        -- Two cities share a deposit across the wrap seam. An unrelated
        -- district and a minor neighbour guard against overbroad writes.
        a,b,far,minor=Map.GetPlot(8,3),Map.GetPlot(1,3),Map.GetPlot(4,4),Map.GetPlot(0,2)
        deposit=Map.GetPlot(0,3)
        a.district,b.district,far.district,minor.district=0,0,0,0
        minor.owner=1
        function sitesFor(c,plots)
            c.GetDistricts=function()
                local list={}
                for _,p in ipairs(plots) do
                    if p.district>=0 and p.owner==c.owner then
                        list[#list+1]=Players[0]:GetDistricts():FindID(p.index)
                    end
                end
                return {GetNumDistricts=function() return #list end,
                        GetDistrictByIndex=function(_,i) return list[i+1] end}
            end
        end
        -- The base fixture uses owner as city ID. We need two distinct
        -- cities of the same owner to exercise the inventory check.
        otherCity.GetID=function() return 1 end
        sitesFor(city,{far,a}); sitesFor(otherCity,{b})
        Cities={GetPlotPurchaseCity=function(p) if p==b then return otherCity end return city end}
        Events=setmetatable({},{__index=function(t,k)
            local e={}; e.Add=function(fn) e.Fire=fn end; t[k]=e; return e
        end})
        GameEvents=Events
        GameInfo.CSC_AdjacencyProviders=info({{ProvideType='SelfBonus'}})
        local rules={
            {ID='M',AdjacencyType='FROM_RINGS_TYPETAG_RESOURCE',CustomAdjacentObject='CLASS_TEST'},
            {ID='D',AdjacencyType='FROM_RINGS_CAO_DISTRICT',CustomAdjacentObject='DISTRICT_TEST'},
        }
    ''' + extra + '''
        for _,r in ipairs(rules) do
            r.ProvideType='SelfBonus'; r.YieldChange=1; r.MustOwn=1; r.DistrictType='DISTRICT_TEST'
        end
        GameInfo.CSC_AdjacencyRules=info(rules)
        function check()
            local n=#writes
            CSC_RefreshAdjacencies()
            assert(n==#writes,'stale property: '..tostring(writes[n+1]))
            assert(minor.properties.CSC_ADJ_M_TOTAL==nil)
            writes={}; calls=0
        end
    ''')
    lua.globals().include = lambda name: lua.execute((CODE / (name + '.lua')).read_text(encoding='utf-8-sig'))
    lua.execute((CODE / 'CSC_AdjacencyGameplay.lua').read_text(encoding='utf-8-sig'))
    lua.execute('''
        assert(#writes==0)
        local original=CSC_Adjacency.Count
        CSC_Adjacency.Count=function(...) calls=calls+1; return original(...) end
        Events.OnGameTurnStarted.Fire()
        check()
    ''')
    return lua


class EventRefresh(unittest.TestCase):
    def test_owner_event_footprint_and_border(self):
        world().execute('''
            local player1=Players[1]
            local rival={owner=1,GetOwner=function() return 1 end,GetID=function() return 7 end}
            sitesFor(rival,{minor})
            player1.GetCities=function() return {Members=function() return ipairs({rival}) end} end
            PlayerManager.GetAliveMajors=function() return {player1,Players[0]} end
            deposit.resource=0
            CSC_RefreshAdjacencies()
            local function verify(n)
                assert(calls==n,'expected '..n..' counts, got '..calls)
                local before=#writes
                CSC_RefreshAdjacencies()
                assert(#writes==before,'full scan corrected an owner event')
                calls=0; writes={}
            end
            calls=0; writes={}
            for _,event in ipairs({'CityProductionCompleted','PlayerTurnStarted',
                    'ResearchCompleted','CivicCompleted','GovernmentPolicyChanged','GovernmentChanged'}) do
                Events[event].Fire(0); verify(6)
                Events[event].Fire(1); verify(2)
            end
            local purchase=Cities.GetPlotPurchaseCity
            Cities.GetPlotPurchaseCity=function(p) if p==minor then return rival end return purchase(p) end
            deposit.owner=1
            Events.CityTileOwnershipChanged.Fire(1,7,0,3)
            assert(a.properties.CSC_ADJ_M_TOTAL==0 and b.properties.CSC_ADJ_M_TOTAL==0)
            assert(minor.properties.CSC_ADJ_M_TOTAL==1)
            verify(6)
            -- A foundation outside the ring may be visible before Civ
            -- announces that district. Initialise its zeroes immediately.
            local newPlot=Map.GetPlot(5,4)
            newPlot.district=0
            newPlot.complete=false
            sitesFor(city,{far,a,newPlot})
            Events.CityTileOwnershipChanged.Fire(1,7,0,3)
            assert(newPlot.properties.CSC_ADJ_M_TOTAL==0)
            verify(8)
            newPlot.district=-1
            Events.CityTileOwnershipChanged.Fire(1,7,0,3)
            verify(8)
            Events.CityTileOwnershipChanged.Fire(1,99,0,3); verify(8)
            Events.ResearchCompleted.Fire(nil); verify(8)
            minor.complete=false
            Events.BuildingConstructed.Fire(0)
            assert(minor.properties.CSC_ADJ_M_TOTAL==0)
            verify(6)
            minor.complete=true
            Events.BuildingConstructed.Fire(0); verify(8)
            -- The player callback can precede the removal event.
            minor.district=-1
            Events.PlayerTurnStarted.Fire(1)
            assert(minor.properties.CSC_ADJ_M_TOTAL==0)
            verify(6)
            minor.district=0
            Events.BuildingConstructed.Fire(1)
            verify(8)
        ''')

    def test_shared_deposit_and_live_knowledge(self):
        world().execute('''
            deposit.resource=0
            Events.ResourceAddedToMap.Fire(0,3,0)
            assert(calls==2 and #writes>0)
            assert(writes[1]:match('^'..b.index..':'), 'sort by plot index')
            assert(a.properties.CSC_ADJ_M_TOTAL==1 and b.properties.CSC_ADJ_M_TOTAL==1)
            check()
            deposit.owner=1; Events.CityTileOwnershipChanged.Fire(1,2,0,3); check()
            deposit.owner=0; deposit.resource=1; Events.ResourceChanged.Fire(0,3,1); check()
            discoveredTech=true; Events.ResearchCompleted.Fire(0,0); check()
            assert(a.properties.CSC_ADJ_M_TOTAL==1)
            deposit.resource=-1; Events.ResourceRemovedFromMap.Fire(0,3,1); check()
            assert(a.properties.CSC_ADJ_M_TOTAL==0)
            Events.FeatureRemovedFromMap.Fire(0,3)
            Events.ImprovementChanged.Fire(0,3)
            Events.RouteRemovedFromMap.Fire(0,3)
            assert(calls==0)
        ''')

    def test_completion_removal_capture_and_bad_inputs(self):
        world().execute('''
            deposit.resource=0; Events.ResourceAddedToMap.Fire(nil,nil); check()
            a.complete=false; Events.DistrictBuildProgressChanged.Fire(0,8,2,8,3,0,0,0,20); check()
            assert(a.properties.CSC_ADJ_M_TOTAL==0)
            a.complete=true; Events.DistrictBuildProgressChanged.Fire(0,8,2,8,3); check()
            assert(a.properties.CSC_ADJ_M_TOTAL==1)
            a.district=-1; Events.BuildingRemovedFromMap.Fire(8,3); check()
            assert(a.properties.CSC_ADJ_M_TOTAL==0)
            a.district=0; Events.DistrictAddedToMap.Fire(0,8,2,8,3); check()
            a.owner=1; Events.CityTransfered.Fire(); check()
            assert(a.properties.CSC_ADJ_M_TOTAL==0)
            b.district=-1; Events.DistrictRemovedFromMap.Fire(); check()
            assert(b.properties.CSC_ADJ_M_TOTAL==0)
            far.complete=false; Events.ResourceChanged.Fire('bad',false); check()
        ''')

    def test_reentrant_and_failing_handlers(self):
        world().execute('''
            local count=CSC_Adjacency.Count
            CSC_Adjacency.Count=function() error('injected') end
            assert(not pcall(Events.ResourceChanged.Fire,0,3))
            CSC_Adjacency.Count=function(...)
                Events.ResourceChanged.Fire(0,3)
                return count(...)
            end
            deposit.resource=0; Events.ResourceChanged.Fire(0,3); check()
            assert(b.properties.CSC_ADJ_M_TOTAL==1)
        ''')

    def test_building_event_updates_only_the_local_working_mill(self):
        world('''
            GameInfo.Districts[0].OnePerCity=1
            GameInfo.Buildings[2].PrereqDistrict='DISTRICT_TEST'
            GameInfo.CSC_AdjacencyUnitSteps=info({{ID='W',MaxAmount=1}})
            rules[3]={ID='W',AdjacencyType='FROM_RINGS_CAO_TERRAIN_SETS',CustomAdjacentObject='IsHills',
                      ModifierOwner='BuildingModifiers',WhoIsTheOwner='BUILDING_MILL',
                      CollectionType='COLLECTION_CITY_DISTRICTS',Rings=0,MinRings=0}
            otherCity.GetBuildings=function()
                return {HasBuilding=function() return otherCity.mill end,
                        IsPillaged=function() return otherCity.pillaged end,
                        GetBuildingLocation=function() return b.index end}
            end
        ''').execute('''
            otherCity.mill=true
            Events.BuildingAddedToMap.Fire(b.x,b.y,2,0,1); check()
            assert(b.properties.CSC_ADJ_W_STEP_1==1 and a.properties.CSC_ADJ_W_STEP_1==0)
            otherCity.pillaged=true; Events.BuildingChanged.Fire(b.x,b.y,2); check()
            assert(b.properties.CSC_ADJ_W_STEP_1==0)
            otherCity.pillaged=false; Events.BuildingChanged.Fire(b.x,b.y,2); check()
            assert(b.properties.CSC_ADJ_W_STEP_1==1)
            -- A normal repair on DX11 delivered only CityProductionUpdated
            -- after the pillage flag cleared. Replay progress, then completion.
            otherCity.pillaged=true; Events.BuildingChanged.Fire(b.x,b.y,2); check()
            Events.CityProductionUpdated.Fire(0,1,7,0,65535)
            assert(calls==0 and #writes==0,'unrelated production refreshed adjacencies')
            Events.CityProductionUpdated.Fire(0,1,2,0,65535); check()
            assert(b.properties.CSC_ADJ_W_STEP_1==0)
            otherCity.pillaged=false
            Events.CityProductionUpdated.Fire(0,1,2,0,65535)
            assert(b.properties.CSC_ADJ_W_STEP_1==1,'repaired Mill missing its step')
            check()
            otherCity.mill=false; Events.BuildingRemovedFromMap.Fire(b.x,b.y); check()
            assert(b.properties.CSC_ADJ_W_STEP_1==0)
        ''')

    def test_wide_or_unfamiliar_rules_use_full_pass(self):
        for rule in ("rules[1].Rings=2", "rules[1].ModifierOwner='BuildingModifiers'",
                     "rules[2].AdjacencyType='FROM_RINGS_CAO_FEATURE'",
                     "rules[2].AdjacencyType='FROM_RINGS_CAO_IMPROVEMENT'",
                     "rules[2].AdjacencyType='FROM_RINGS_SPECIFIC_WONDER'"):
            with self.subTest(rule=rule):
                world(rule).execute('''
                    Events.ImprovementChanged.Fire(0,3); assert(calls>=3); check()
                    Events.ResourceChanged.Fire(0,3); assert(calls>=3); check()
                ''')


if __name__ == '__main__':
    unittest.main()
