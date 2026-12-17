"""Use the real standalone comparison and UI reader with counted native calls."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime


ROOT = Path(__file__).resolve().parents[4]/'Civ Supply Chains/Lua_UI'


class OrdinaryPreview(TestCase):
    def test_six_reads_for_lite_and_full_catalogue_for_other_consumers(self):
        vm = LuaRuntime()
        vm.execute('ExposedMembers={}')
        vm.execute((ROOT/'Adjacencies/CSC_AdjacencyUI.lua').read_text(encoding='utf-8-sig'))
        script=(ROOT/'AI/CSC_AI_Lite.lua').read_text(encoding='utf-8-sig')
        # Use noncontiguous, mixed game indices. A private entry between
        # Food and Production should never shift the meaning of the cache.
        vm.execute("""
            local workshop=0
            local calls,revision,fail=0,0,false
            local plot={GetDistrictType=function()return -1 end,
                GetAdjacencyYield=function(self,p,c,d,ix)
                    assert(p==1 and c==7 and d==3)
                    calls=calls+1
                    if fail and ix==8 then error('unavailable') end
                    return revision+ix
                end}
            Map={GetPlotByIndex=function()return plot end}
            CityManager={GetCity=function()return {} end}
            Game={GetCurrentGameTurn=function()return 10 end}
            local types,rows={},{}
            for i,k in ipairs({'FOOD','CSC_AI_PLACEMENT','CULTURE','FAITH','GOLD',
                                'CSC_AI_RECOVER_FARM','PRODUCTION','SCIENCE'}) do
                local name='YIELD_'..k
                rows[i]={Index=i,YieldType=name}
                types[name]=rows[i]
            end
            GameInfo={Yields=setmetatable(types,{__call=function()
                local i=0
                return function() i=i+1;return rows[i] end
            end})}
            local ui=ExposedMembers.CSC_Adjacency
        """ + script[script.index('local ordinaryYields='):script.index('local function joinsPreservedQuarter(')] + """
            local function preview()
                return ordinaryAdjacency({geometry={index=44},site={}},ui,1,7,3)
            end
            local a=preview()
            assert(calls==6 and a.YIELD_SCIENCE==8 and a.YIELD_FOOD==1)
            assert(not a.YIELD_CSC_AI_PLACEMENT and not a.YIELD_CSC_AI_RECOVER_FARM)
            revision=100
            assert(preview().YIELD_PRODUCTION==107 and calls==12)
            workshop=1
            local b=preview()
            assert(b.YIELD_CSC_AI_PLACEMENT==102 and calls==20)
            local c=ui.GetDistrictAdjacency(1,7,44,3).yields
            assert(c.YIELD_CSC_AI_RECOVER_FARM==106 and calls==28)
            for _,k in ipairs(ordinaryYields) do assert(c[k]==a[k]+100) end
            workshop=0
            fail=true
            assert(not preview())
        """)
