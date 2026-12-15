"""Full is an independent production comparator for the standalone trials."""
import unittest

from lite_investment_benchmark import audit_full
from lite_investment_results import base_catalogue, measures, pool, review_counts
from service_proxy_results import STOREKEEPER


class FullCoverage(unittest.TestCase):
    def test_old_opening_retains_shared_base_and_excludes_specialty(self):
        import gzip
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'old'
            path.mkdir()
            rows = [{'tag':'CLASS_CSC_'+name,'type':'FLAX'}
                    for name in ('BAKERS_BASE','TAILORS_BASE','OTHER_SPEC')]
            with gzip.open(path.parent/'opening-map.json.gz','wt') as f:
                json.dump({'material_tags':rows},f)
            self.assertEqual(base_catalogue([path]),{('BAKERS','FLAX'),('TAILORS','FLAX')})
            (path/'base-tags.json').write_text('[["OTHER","X"]]')
            self.assertEqual(base_catalogue([path]),{('OTHER','X')})
            (path/'Lua.log').write_text('Unrelated:\t\nCSC_LOCAL_CUE_REVIEW\t30\t1\t1\t4\t2\n')
            self.assertEqual(review_counts(path)['spatial'],1)

    def test_two_industry_and_whole_game_totals(self):
        counts = {STOREKEEPER:60, 'BUILDING_CSC_TAILORS_STAGE_2_SERVICE':30,
                  'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE':45}
        result = measures(dict(services={k:dict(active_chain_turns=n) for k,n in counts.items()},
                               turn_seconds={'mean':5}))
        self.assertEqual(result,dict(total=135,non_storekeeper=75,bakers_tailors=90,
                                     apothecaries=45,mean_seconds=5))

    def test_share_uses_pooled_differences_and_matched_timing(self):
        def game(samples, stock, lite, full):
            return dict(samples=samples,profiles={
                name:dict(performance=dict(total=n,mean_seconds=t,non_storekeeper=10))
                for name,(n,t) in [('stock',stock),('candidate',lite),('full',full)]})
        report = pool([game(100,(20,2),(100,3),(120,5)),
                       game(200,(80,4),(60,4),(100,5))])
        self.assertAlmostEqual(report['candidate']['share']['mean_seconds'],0.2)
        self.assertAlmostEqual(report['candidate']['share']['total'],0.5)
        self.assertIsNone(report['candidate']['share']['non_storekeeper'])

    def test_partial_coverage_survives_one_published_packet(self):
        log = """CSC_AI_PROCESSING turn=1 published=1 ok=1 wallMicros=7
CSC_AI_PROCESSING turn=2 published=1 ok=1 wallMicros=12
CSC_AI_PROCESSING turn=4 published=0 ok=0 wallMicros=5
CSC_AI_INDUSTRY_PLACEMENT_FAILED"""
        self.assertEqual(audit_full(log,4), dict(published=1,failed=1,missing=[3],
                                                faults=['CSC_AI_INDUSTRY_PLACEMENT_FAILED']))
