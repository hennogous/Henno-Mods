"""Verify that the benchmark counts bound and active guidance separately."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lupa.lua51 import LuaRuntime

from lite_investment_results import review_counts


class ModifierCensus(unittest.TestCase):
    def test_existing_service_census_also_counts_dormant_bindings(self):
        source = Path(__file__).with_name('later_stage_service_watch.lua').read_text(encoding='utf8')
        vm = LuaRuntime()
        lines = []
        vm.globals().capture = lines.append
        vm.execute("""
            include=function()end
            print=capture
            Game={GetCurrentGameTurn=function()return turn end}
            local root={root='ROOT',leaf='LEAF',service='SERVICE',quarter='Q',stage=2}
            CSC_AI_EconomyFacts={ServiceCatalogue=function()return {byProducer={{root}}}end}
            local names={'CSC_AI_VOC_Q__F_PLAINS','CSC_AI_VOC_Q__X_PLAINS',
                'CSC_AI_VOC_Q__F_HILLS','CSC_AI_SERVICE_SITE_PRIORITY_HOST','ROOT','LEAF',42}
            GameEffects={
                GetModifiers=function()return {1,2,3,4,5,6,7}end,
                GetModifierDefinition=function(i)return {Id=names[i]}end,
                GetModifierActive=function(i)return i~=2 end,
                GetModifierOwner=function(i)return ({11,11,12,12,20,21})[i]end,
                GetModifierSubjects=function()return {21}end,
                GetModifierSubjectCount=function()return 1 end,
                GetObjectString=function(id)return 'Owner: 1 District: '..id end}
        """)
        for t in (24,25):
            vm.globals().turn=t
            vm.execute(source)
        self.assertIn('CSC_MILESTONE_SERVICE_END\t24\t1\t0',lines)
        self.assertIn('CSC_MILESTONE_SERVICE_END\t25\t1\t0',lines)
        with TemporaryDirectory() as root:
            path=Path(root)
            (path/'Lua.log').write_text('\n'.join(lines))
            samples=review_counts(path)['modifier_census']
        self.assertEqual(list(samples),['25'])
        self.assertEqual(samples['25']['quarter'],dict(bound=3,active=2,owners=2,most_per_owner=2))
        self.assertEqual(samples['25']['customer']['bound'],1)
        self.assertEqual(samples['25']['guard']['bound'],0)
