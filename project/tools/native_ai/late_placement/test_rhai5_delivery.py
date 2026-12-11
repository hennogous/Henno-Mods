"""Check packaging and mode isolation before a real ModInUse replay."""
from itertools import product
import unittest
import xml.etree.ElementTree as ET

from lupa.lua51 import LuaRuntime

import rhai5_delivery as delivery
from driver import HERE


def accepted(gate, active, advanced):
    for criterion in gate:
        if criterion.tag=='ModInUse':
            if (criterion.text in active)==(criterion.get('inverse')=='1'):
                return False
        else:
            assert criterion.tag=='ConfigurationValueMatches'
            assert criterion.findtext('ConfigurationId')=='CSC_ADVANCED_AI_PLANNING'
            assert criterion.findtext('Group')=='Game'
            if str(advanced)!=criterion.findtext('Value'):
                return False
    return True


class DeliveryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original=f"""<Mod id="{delivery.CSC}">
            <ActionCriteria><Criteria id="BASE"/></ActionCriteria>
            <InGameActions>
            <UpdateDatabase id="connector"><Properties><LoadOrder>800011</LoadOrder></Properties>
            <File>{delivery.CONNECTOR}</File></UpdateDatabase>
            <AddGameplayScripts id="main"><Properties><LoadOrder>999991</LoadOrder></Properties>
            <File>{delivery.ENTRY}</File></AddGameplayScripts>
            </InGameActions><Files/></Mod>""".encode()
        cls.overlay=delivery.package(cls.original)
        cls.mod=ET.fromstring(cls.overlay[delivery.MANIFEST])

    def test_sql_and_gameplay_have_the_same_exclusive_gate(self):
        modes=(delivery.RHAI5,delivery.DEV_CE,delivery.TEST_CE)
        gates={g.get('id'):g for g in self.mod.find('ActionCriteria')}
        for flags in product((0,1),repeat=3):
            active={k for k,flag in zip(modes,flags) if flag}
            for advanced in (None,0,1):
                lite=delivery.RHAI5 in active and (not any(flags[1:]) or advanced==0)
                files=[a.findtext('File') for a in self.mod.find('InGameActions')
                       if not a.findtext('Criteria') or accepted(gates[a.findtext('Criteria')],active,advanced)]
                extra=[delivery.SQL,delivery.LUA] if lite else []
                self.assertEqual(files,[delivery.CONNECTOR,*extra,delivery.ENTRY],(flags,advanced))
        self.assertEqual([f.text for f in self.mod.find('Files')],[delivery.SQL,delivery.LUA])
        with self.assertRaises(RuntimeError):
            delivery.package(self.overlay[delivery.MANIFEST])

    def test_workshop_listener_requires_single_player_and_a_planner(self):
        vm=LuaRuntime()
        vm.execute("""
            GameConfiguration={IsAnyMultiplayer=function()return mp end,IsHotseat=function()return hot end}
            GameInfo={Strategies=function()
                local sent=false
                return function()
                    if not sent and planner then sent=true;return {StrategyType='RH_MICRO_DPLAN_NUDGE'} end
                end
            end,CSC_AI_LightInvestments={},CSC_AI_LightSupply={}}
            GameInfo.GlobalParameters={RH_DPLAN_ENABLED={}}
            print=function()end
        """)
        probe=vm.compile((HERE/'rhai5_entry.lua').read_text()+'\nreturn true')
        for mp,hot,planner,enabled in product((False,True),repeat=4):
            vm.globals().mp=mp
            vm.globals().hot=hot
            vm.globals().planner=planner
            vm.globals().GameInfo.GlobalParameters.RH_DPLAN_ENABLED.Value=int(enabled)
            self.assertEqual(bool(probe()),planner and enabled and not mp and not hot)
        vm.execute('mp=false;hot=false;GameConfiguration.IsHotseat=nil')
        self.assertTrue(probe())
        vm.execute('mp=true')
        self.assertFalse(probe())
        vm.execute('mp=false;GameInfo.CSC_AI_LightSupply=nil')
        self.assertFalse(probe())
        self.assertIn(b'servicePolicy.deferFirstReview=true',self.overlay[delivery.LUA])
        self.assertIn(b'if disabled or not singlePlayer() then return end',self.overlay[delivery.LUA])
        self.assertIn(b'not servicePolicy.isSinglePlayer()',self.overlay[delivery.LUA])

    def test_profile_is_general_gameplay_code_and_compiles_without_ce(self):
        script=self.overlay[delivery.LUA]
        LuaRuntime().compile(script)
        for forbidden in (b'CE_AIDistrict',b'FireTuner',b'CSC_HANDOFF_INSTALLED',b'CSC_BUILDING_COMPETITION',
                          b'81226097',b'51226097',b'101226097',b'CreateIncompleteDistrict'):
            self.assertNotIn(forbidden,script)
        self.assertIn(b'local serviceCustomerTrial=nil',script)
        self.assertIn(b'CSC_LITE_RESPONSIVE_REVIEWS_READY',script)
        self.assertIn(b'CSC_AI_RH_FIRST_PRODUCERS',self.overlay[delivery.SQL])
        self.assertNotIn(b'CSC_AI_RH_FIRST_BUYERS',self.overlay[delivery.SQL])
