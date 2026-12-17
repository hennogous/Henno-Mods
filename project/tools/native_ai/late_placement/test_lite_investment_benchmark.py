"""Full is an independent production comparator for the standalone trials."""
import unittest

from lite_investment_benchmark import audit_full
from lite_investment_results import (base_catalogue, district_starts, local_customer, measures, outside_center,
                                     pool, review_counts, source_cities)
from service_proxy_results import STOREKEEPER


class FullCoverage(unittest.TestCase):
    def test_return_intervals_are_separate_and_still_in_the_overall_mean(self):
        from lite_investment_results import handoff_timing
        def game(clock):
            return dict(samples=len(clock),profiles={'lite':dict(
                performance=dict(total=1,mean_seconds=sum(clock.values())/len(clock)),
                handoff_timing=handoff_timing(clock,sorted(clock)))})
        report=pool([game({2:3,3:6,4:15}),game({8:9,9:12})])['lite']
        self.assertEqual(report['mean_seconds'],9)
        self.assertEqual(report['handoff_timing']['interior'],dict(samples=3,mean=6,maximum=9))
        self.assertEqual(report['handoff_timing']['return'],dict(samples=2,mean=13.5,maximum=15))
        with self.assertRaises(RuntimeError):
            handoff_timing({5:20},[5])

    def test_source_uses_founding_center_and_only_shared_turns_for_original_owner(self):
        starts = {(1,10): [(8,444,'DISTRICT_CITY_CENTER')], (2,10): [(15,555,'DISTRICT_CITY_CENTER')]}
        founders = {(1,42): dict(city=(1,10),founded=20,supplied=True,industry='Q'),
                    (2,42): dict(city=(2,10),founded=60,supplied=False,industry='R')}
        links = [dict(player=p,source=q,turns=[80,81,82]) for p,q in [(1,42),(1,42),(2,99),(3,42)]]
        result = source_cities(starts,founders,{1,2},links,{80,82})
        self.assertEqual(result['centers'],[(1,444,8),(2,555,15)])
        self.assertEqual([(r['center'],r['turns']) for r in result['quarters']],[(444,4),(555,0)])
        self.assertEqual(result['other_turns'],2)

    def test_prior_site_uses_completed_reviews_and_respects_withdrawal(self):
        import tempfile
        from pathlib import Path
        lines=['CSC_QUARTER_WATCH_DISTRICT_INDEX\tindex=37\tdistrictType=Q']
        for city,review in [(10,38),(11,37),(12,42)]:
            lines.append(f'CSC_LIGHT_PLAN_SUPPLY\t{review}\t1\t{city}\tQ\t88\t9\t-1')
            if city==12:
                lines.append(f'CSC_FLOOR_REVIEW\t48\t1\t{city}\tQ\t3\t0\ttrue\t-1\t-')
            lines.append(f'CSC_LIGHT_PLAN_SUPPLY\t50\t1\t{city}\tQ\t89\t9\t-1')
            lines.append(f'CSC_QUARTER_WATCH_SITE\tplayer=1\tcity={city}\tdistrictID={city+50}'
                         '\tturn=50\tplot=88\tdistrict=37\tquarterType=Q\tbase=2\tevent=foundation')
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/'Lua.log').write_text('\n'.join(lines))
            _,founders=district_starts(folder)
            self.assertEqual([(v['earlier_review'],v['suggested']) for v in founders.values()],
                             [(38,88),(None,None),(48,None)])

    def test_reserved_penalties_are_separate_from_failed_encodings(self):
        import tempfile
        from pathlib import Path
        lines=['CSC_QUARTER_WATCH_DISTRICT_INDEX\tindex=37\tdistrictType=Q']
        for i,(tag,good,floor,target) in enumerate([
                ('CSC_TRIAL_NO_LAYOUT',0,'true',-1),('CSC_LITE_NO_BASE',0,'true',-1),
                ('CSC_VOCAB_FOG_DEFERRED',0,'false',-1),('',0,'false',-1),
                ('',1,'false',-1),('',1,'true',88)]):
            if tag:
                lines.append(f'CSC_AI_Lite: {tag}\t80\t2\t{i}\tQ')
            lines.append(f'CSC_FLOOR_REVIEW\t80\t2\t{i}\tQ\t4\t{good}\t{floor}\t{target}\t-')
            lines.append(f'CSC_QUARTER_WATCH_SITE\tplayer=2\tcity={i}\tdistrictID={i+100}'
                         '\tturn=84\tplot=99\tdistrict=37\tquarterType=Q\tbase=0\tevent=foundation')
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/'Lua.log').write_text('\n'.join(lines))
            _,founders=district_starts(folder)
            self.assertEqual([v['screen'] for v in founders.values()],
                ['rejected_penalty','no_base','incomplete','rejected','no_pattern','target'])
            self.assertTrue(all(v['suggested'] is None for v in founders.values()))

    def test_customer_timing_uses_only_same_city_foundations_by_the_cutoff(self):
        quarter = dict(profile='Q',plot=5,customers=[])
        records = [(60,5,'DISTRICT_CSC_Q_QUARTER'),(80,9,'UNIQUE'),(150,7,'HUB')]
        def category(t):
            return local_customer(quarter,{'UNIQUE','HUB'},records,t)
        self.assertEqual(category(70),'no_local_start')
        self.assertEqual(category(90),'elsewhere_later')
        records.append((45,22,'HUB'))
        self.assertEqual(category(70),'elsewhere_earlier')
        records.append((60,15,'UNIQUE'))
        self.assertEqual(category(70),'elsewhere_same_turn')
        self.assertEqual(category(90),'elsewhere_later')
        quarter['customers'] = [['30','2','HUB','true','0']]
        self.assertEqual(category(90),'local_or_neighbor_adjacent')

    def test_outside_center_counts_each_supplied_quarter_once_without_mixing_stages(self):
        quarter = dict(profile='Q',ready=True,player=2,materials=[['1','BASE','X','true']],
                       producers=[['2','P2','2'],['4','P4','2']],sales=[],customer_hosts=[],
                       customers=[['1','2','DISTRICT_CITY_CENTER','true','2'],
                                  ['2','2','HARBOR','true','0'],['3','3','HUB','true','2'],
                                  ['4','4','DISTRICT_WONDER','true','2']])
        rows = [quarter,dict(quarter,player=3),dict(quarter,ready=False)]
        counts = outside_center(rows,{2})['Q']
        self.assertEqual(counts,dict(operational_quarter=1,working_base=1,adjacent_host=1,
                                    supplied_host=1,either_side_can_close=1))
        quarter['materials'].append(['5','SPEC','Y','true'])
        self.assertEqual(outside_center(rows,{2})['Q']['buildings_ready'],1)
        quarter['customers'] = [['1','2','DISTRICT_CITY_CENTER','true','2'],
                                ['2','3','HUB','false','2'],['4','4','DISTRICT_WONDER','true','0']]
        self.assertEqual(outside_center(rows,{2})['Q'],dict(operational_quarter=1,working_base=1))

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

    def test_repeated_survey_compares_city_signals_and_consumes_building_only_events(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            lines=[]
            for t,plot in [(1,55),(4,55),(6,60),(10,60)]:
                lines.extend([f'CSC_LITE_REVIEW_DUE\t{t}\t2\t3\tmapped_building',
                              f'CSC_LIGHT_PLAN_SUPPLY\t{t}\t2\t3\tQ\t5\t{plot}\t-1',
                              f'CSC_LOCAL_CUE_REVIEW\t{t}\t2\t3\t4\t2'])
            lines.extend(['CSC_LITE_REVIEW_DUE\t11\t2\t3\tmapped_building',
                          'CSC_LITE_BUILDING_REVIEW\t12\t2\t3',
                          'CSC_LOCAL_CUE_REVIEW\t19\t2\t3\t4\t2'])
            (path/'Lua.log').write_text('\n'.join(lines))
            report=review_counts(path)['spatial_by_first_event']
            self.assertEqual(report['mapped_building'],dict(surveys=4,within_three=2,same_offer_within_three=1))
            self.assertEqual(report['ordinary'],dict(surveys=1))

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

    def test_density_pools_simultaneous_city_and_link_counts(self):
        def game(cities,links):
            return dict(samples=12,profiles={name:dict(
                performance=dict(total=links,mean_seconds=3),
                city_samples=dict(city_observations=cities,links=links,
                                  non_storekeeper=1,bakers_tailors=2))
                for name in ('stock','full','candidate')})
        report=pool([game(10,5),game(90,10)])['candidate']
        self.assertEqual(report['per_100_cities'],dict(links=15,non_storekeeper=2,bakers_tailors=4))
        self.assertEqual(report['total'],15)
        self.assertNotIn('per_100_cities',report['added'])

    def test_late_timing_and_early_opportunities_have_separate_denominators(self):
        def game(n,seconds,peaktime,offers,turns):
            return dict(samples=n+5,profiles={'lite':dict(
                performance=dict(total=turns,mean_seconds=3),
                timing_by_50_turns={'1-50':dict(samples=5,mean=2,maximum=3),
                                    '201-250':dict(samples=n,mean=seconds,maximum=peaktime)},
                early_customers=dict(opportunities=offers,seller_turns=turns,
                                     per_opportunity=turns/offers if offers else None))})
        report=pool([game(10,4,9,0,0),game(20,7,8,2,70),game(10,6,6,3,15)])['lite']
        self.assertEqual(report['early_customers']['per_opportunity'],17)
        self.assertEqual(report['maximum_seconds'],9)
        self.assertEqual(report['timing_by_50_turns']['201-250'],dict(samples=40,mean=6,maximum=9))

    def test_partial_coverage_survives_one_published_packet(self):
        log = """CSC_AI_PROCESSING turn=1 published=1 ok=1 wallMicros=7
CSC_AI_PROCESSING turn=2 published=1 ok=1 wallMicros=12
CSC_AI_PROCESSING turn=4 published=0 ok=0 wallMicros=5
CSC_AI_INDUSTRY_PLACEMENT_FAILED"""
        self.assertEqual(audit_full(log,4), dict(published=1,failed=1,missing=[3],
                                                faults=['CSC_AI_INDUSTRY_PLACEMENT_FAILED']))
