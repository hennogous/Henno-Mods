"""Check the actual AI Lite clue selector against safe and ambiguous supplier layouts."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class SupplyGuard(unittest.TestCase):
    def setUp(self):
        source=Path(__file__).with_name('ai_lite_supply_guard.lua').read_text()
        self.lua=LuaRuntime()
        self.lua.execute("GameInfo={Districts=function()return function()end end,Modifiers=function()return function()end end};servicePolicy={}")
        self.choose=self.lua.execute(source+'\nreturn guardClue')

    def selected(self,rows):
        return self.choose(self.lua.eval('function() return {'+rows+'} end')())

    def test_single_clue_spares_the_alternative(self):
        rows="""{threatened=true,geometry={known=true,clues={HILL=1,RIVER=1}}},
                {geometry={known=true,clues={RIVER=1}}}"""
        self.assertEqual(self.selected(rows),'HILL')

    def test_abstains_on_identical_sites_or_no_alternative(self):
        target="{threatened=true,geometry={known=true,clues={HILL=1}}}"
        self.assertIsNone(self.selected(target))
        self.assertIsNone(self.selected(target+",{geometry={known=true,clues={HILL=1}}}"))

    def test_unknown_frontier_and_finite_band(self):
        self.assertIsNone(self.selected("""{threatened=true,geometry={known=true,clues={HILL=2}}},
                                        {geometry={known=true,clues={}}}"""))
        self.assertEqual(self.selected("""{threatened=true,geometry={known=true,clues={HILL=1,RIVER=1}}},
                                         {geometry={known=false,clues={}}}"""),'RIVER')

    def test_threshold_keeps_equal_alternatives_and_refuses_stronger_collateral(self):
        self.lua.execute("""
            partners={[36]={[6]=true}}
            city={GetID=function()return 4 end}
            host={Index=6}
            tiedGold=1; weakerGold=0; linked=true
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(pid,cid,index,district)
                local gold=index==3 and weakerGold or index==2 and tiedGold or 1
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=gold,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            Map={GetAdjacentPlot=function(x,y,d)
                if x==2 and d==0 and linked then return {GetIndex=function()return 50 end} end
            end}
            function row(index,count)
                return {owned=true,geometry={index=index,known=true,clues={TERRAIN_PLAINS=count}},
                    site={plot={GetX=function()return index end,GetY=function()return 0 end}}}
            end
            function check()
                local risk=row(1,6);risk.threatened=true;risk.site.suppliers={[50]=36}
                return servicePolicy.guardThreshold(city,2,host,{risk,row(2,4),row(3,6)})
            end
        """)
        source=Path(__file__).with_name('ai_lite_customer_guard_threshold.lua').read_text()
        self.lua.execute(source)
        self.assertEqual(self.lua.eval('check()'),'TERRAIN_PLAINS_AT_6')
        self.lua.execute('weakerGold=2')
        self.assertIsNone(self.lua.eval('check()'))
        self.lua.execute('weakerGold=0;tiedGold=0')
        self.assertIsNone(self.lua.eval('check()'))
        self.lua.execute('tiedGold=1;linked=false')
        self.assertIsNone(self.lua.eval('check()'))

    def test_feature_guard_keeps_an_equal_owned_alternative_for_working_base(self):
        self.lua.execute("""
            partners={[37]={[6]=true}}
            city={GetID=function()return 4 end}; host={Index=6}
            substituteGold=3; collateralGold=2; working=true; owned=true; known=true
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(pid,cid,index,district)
                local gold=index==1929 and 3 or index==2004 and substituteGold or collateralGold
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=gold,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            function check()
                local risk={owned=true,threatened=true,site={workingBaseSuppliers=working and {[37]=true} or nil},
                    geometry={index=1929,known=true,clues={FEATURE_FLOODPLAINS_PLAINS=4,TERRAIN_PLAINS=5}}}
                local safe={owned=owned,site={},
                    geometry={index=2004,known=known,clues={FEATURE_FLOODPLAINS_PLAINS=3,TERRAIN_PLAINS=6}}}
                local spill={owned=true,site={},
                    geometry={index=2003,known=true,clues={FEATURE_FLOODPLAINS_PLAINS=4,TERRAIN_PLAINS=6}}}
                return servicePolicy.guardWorkingBase(city,3,host,{risk,safe,spill})
            end
        """)
        folder=Path(__file__).parent
        threshold=(folder/'ai_lite_customer_guard_threshold.lua').read_text()
        feature=(folder/'ai_lite_working_base_guard.lua').read_text()
        self.lua.execute(threshold+'\n'+feature)
        self.assertEqual(self.lua.eval('check()'),'FEATURE_FLOODPLAINS_PLAINS_AT_4')
        for field,value,reset in (('working','false','true'),('owned','false','true'),
                                  ('known','false','true'),('substituteGold','2','3'),
                                  ('collateralGold','3','2')):
            with self.subTest(field=field):
                self.lua.execute(f'{field}={value}')
                self.assertIsNone(self.lua.eval('check()'))
                self.lua.execute(f'{field}={reset}')
