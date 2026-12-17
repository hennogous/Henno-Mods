"""Verify that the benchmark counts bound and active guidance separately."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lupa.lua51 import LuaRuntime

from lite_investment_results import review_counts


class ModifierCensus(unittest.TestCase):
    def test_saved_quarter_signs_count_subjects_separately_from_live_owners(self):
        source=Path(__file__).with_name('lite_service_unlock_watch.lua').read_text(encoding='utf8')
        rows=[]
        vm=LuaRuntime()
        vm.globals().record=lambda *row:rows.append(row)
        vm.execute("""
            local print=record
            local Game={GetCurrentGameTurn=function()return 175 end}
            local names={'CSC_AI_VOC_DISTRICT_CSC_Q_QUARTER__X_TERRAIN_GRASS',
                'CSC_AI_VOC_DISTRICT_CSC_Q_QUARTER__X_TERRAIN_COAST',
                'CSC_AI_VOC_DISTRICT_CSC_Q_QUARTER__U_TERRAIN_GRASS',42,
                'CSC_AI_GUARD_Q__N_TERRAIN_COAST'}
            local GameEffects={
                GetModifiers=function()return {1,2,3,4,5}end,
                GetModifierDefinition=function(i)return {Id=names[i]}end,
                GetModifierActive=function(i)return i~=3 end,
                GetModifierSubjectCount=function(i)return i==2 and 0 or 1 end}
        """ + source[source.index('if GameEffects and'):source.index('local goals=')])
        counts={sign:(n,active) for _,_,sign,n,active in rows}
        self.assertEqual((counts['X'],counts['U'],counts['N']),((2,1),(1,0),(0,0)))

    def test_coastal_work_and_locked_site_leaders_are_separate(self):
        lines=[
            'CSC_LITE_OFFSHORE\t34\t3\t65536\t4',
            'CSC_LITE_OFFSHORE\t38\t3\t65536\t2',
            'CSC_LITE_OFFSHORE\t38\t4\t65536\t1',
            'CSC_LITE_OPENING_RANK\t34\t3\t65536\t38\t2066\t2066\t1\t1993\t2\t4',
            'CSC_LITE_FUTURE_TERRAIN\t34\t3\t65536\t38\t2066\t2066\t1\t1993\t2',
            'CSC_LITE_OPENING_RANK\t39\t4\t65536\t38\t120\t121\t1\t122\t3\t5',
        ]
        with TemporaryDirectory() as root:
            path=Path(root)
            (path/'Lua.log').write_text('\n'.join('CSC_AI_Lite: '+s for s in lines))
            counts=review_counts(path)
        self.assertEqual((counts['offshore_cities'],counts['offshore_surveys'],counts['offshore_hexes']),(2,3,7))
        self.assertEqual((counts['opening_reviews'],counts['opening_reranks']),(2,1))
        self.assertEqual(counts['locked_host_reviews'],1)
        self.assertNotIn('locked_host_reranks',counts)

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
            CSC_AI_EconomyFacts={ServiceCatalogue=function()return {byProducer={{root}},omissions={}}end}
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

        # A timed replay can install the UI clock after the observer.
        # Losing that diagnostic must never take down the Service readings.
        vm.globals().print = lambda *args: lines.append('\t'.join(map(str, args)))
        vm.execute("""
            CSC_MILESTONE_SERVICE_EVERY_TURN=true
            CSC_MILESTONE_INCLUDE_HANDOFFS=true
            Events={TurnBegin={Add=function(f) run=f end}}
        """)
        vm.execute(source)
        vm.execute("""
            turn=26;run()
            local now=1
            ExposedMembers={CSC_ReplaySeconds=function()now=now+0.125;return now end}
            turn=27;run();run()
            ExposedMembers.CSC_ReplaySeconds=function()error('Timer lost')end
            turn=28;run()
        """)
        self.assertIn('CSC_MILESTONE_SERVICE_END\t28\t1\t0', lines)
        self.assertEqual([x for x in lines if x.startswith('CSC_SERVICE_OBSERVER_SECONDS')],
                         ['CSC_SERVICE_OBSERVER_SECONDS\t27\t0.125000'])
