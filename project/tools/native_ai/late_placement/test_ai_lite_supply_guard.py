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
