"""Use the same compact-floor code as the isolated diagnostic pin."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime

from lite_compact_floor import solver, variant
from rhai5_delivery import LUA


class CompactFloor(TestCase):
    def test_rounding_and_stable_ties(self):
        choose=solver()
        self.assertEqual(choose([{'A':4,'B':2}]),{'A'})
        self.assertEqual(choose([{'A':3,'B':2}]),{'A','B'})
        self.assertEqual(choose([{'B':2,'A':2,'C':2}]),{'A','B'})
        self.assertEqual(choose([{'A':4,'B':2},{'C':4,'B':2}]),{'A','C'})
        self.assertFalse(choose([{}]))

    def test_publisher_updates_observed_terrain_without_leaking_into_real_offers(self):
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        source=variant({LUA:(root/LUA).read_bytes()})[LUA].decode()
        LuaRuntime().execute("""
            local workshop,pairPolicy=0,{}
            local types={{TerrainType='A'},{TerrainType='B'}}
            local GameInfo={Terrains=setmetatable(types,{__call=function()
                local i=0
                return function() i=i+1 return types[i] end
            end})}
            local function zero()return 0 end
            local city={GetX=zero,GetY=zero,GetID=zero}
            local profile={district={DistrictType='Q',Coast=0}}
            local switch,reads,hidden=false,0,false
            local PlayersVisibility={[1]={IsRevealed=function(_,i)return not (hidden and i==1) end}}
            local function plot(i)
                return {GetX=function()return i end,GetY=zero,
                    IsWater=function()return i~=1 end,
                    GetTerrainType=function()
                        assert(not (hidden and i==1))
                        if i==1 then return 1 end
                        return ((i<=5)~=switch) and 1 or 2
                    end}
            end
            local Map={GetPlotXYWithRangeCheck=function(_,_,dx,dy,r)
                local i=(dy+4)*9+dx+5
                if r==4 and i<=7 then return plot(i) end
                if r==3 and dx==1 and dy==0 then return plot(1) end
            end,GetPlotDistance=function()return 1 end,
            GetAdjacentPlot=function(x,y,d)reads=reads+1 return plot(d+2) end}
            local function print()end
            local function memoizedCue()return {floor=true},0 end
        """ + source[source.index('local function floorTerrains('):source.index('local activeByPlot,')] + """
            local sites={{},frontierAll={},frontierWeak={}}
            local function run()
                return table.concat(effectiveRules(pairPolicy.choose(sites,city,1,profile,3,{})),',')
            end
            assert(run()=='N_A' and reads==6)
            assert(run()=='N_A' and reads==6)
            switch=true
            assert(run()=='N_B' and reads==12)
            sites.futureBase=true
            assert(run()=='F_A,F_B' and reads==12)
            sites.futureBase=false
            hidden=true
            assert(run()=='X_A,X_B' and reads==12)
            workshop=1
            assert(run()=='F_A,F_B' and reads==12)
        """)
