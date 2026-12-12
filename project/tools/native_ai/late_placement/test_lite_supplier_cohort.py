"""The supplier log identifies a plot, but a Service belongs to one district."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from service_proxy_results import base_loss_cohort


class FoundationReadiness(TestCase):
    def test_move_onto_shared_supplier_is_separate_from_initial_placement(self):
        with TemporaryDirectory() as name:
            root = Path(name)
            (root/'source.json').write_text(json.dumps(dict(original_ai=[4],map_signature=[74])))
            (root/'protocol.json').write_text(json.dumps(dict(turn=250,rhai5='workshop')))
            rows=['CSC_QUARTER_WATCH_DISTRICT_INDEX\tindex=6\tdistrictType=DISTRICT_COMMERCIAL_HUB',
                  'RH_m028: K243 T125 P4 VALENCIA DISTRICT_COMMERCIAL_HUB~00c~68,39~1b9~1',
                  'RH_m028: K247 T143 P4 VALENCIA DISTRICT_COMMERCIAL_HUB (68,39) -> (70,37~1bo~29.2 -> 63.0~1bw~125)',
                  'CSC_QUARTER_WATCH_HARVEST\tturn=143\tplayer=4\tplot=2808\tunit=11206661',
                  'RH_m028: K228 T144 P4 OTHER DISTRICT_COMMERCIAL_HUB (67,39) -> (70,37~1bo~']
            for i,plot in enumerate((2734,2735,2883)):
                rows.extend([f'CSC_QUARTER_WATCH_SITE\tturn=125\tplayer=4\tplot={plot}\tdistrictID={i+1}'
                             '\tquarterType=Q\tbase=1\tbaseWorking=1\tevent=foundation',
                             f'CSC_QUARTER_WATCH_SUPPLIER_LOSS\tturn=144\tplayer=4\tquarter={plot}\tsupplier=2808'
                             '\tclass=base\tlastDeposit=true\tlastWorking=false\townerAfter=4\tdistrict=6'])
            (root/'Lua.log').write_text('\n'.join(rows))
            result = base_loss_cohort(root)
            self.assertEqual(result['harvest_jobs']['operations'],0)
            self.assertEqual(result['harvests_at_district_losses']['operations'],1)
            cases = result['first_loss_cases']
            self.assertEqual(len(cases),3)
            for case in cases:
                self.assertIsNone(case['rhai5_direct_placement_turn'])
                self.assertEqual(case['rhai5_relocation'],
                                 dict(event='K247',turn=143,city='VALENCIA',from_plot=2954))

    def test_refounded_quarter_and_recapture(self):
        def site(turn, producer, working, event='foundation'):
            return (f'CSC_QUARTER_WATCH_SITE\tturn={turn}\tplayer=1\tplot=90\t'
                    f'districtID={producer}\tquarterType=Q\tbase=1\tbaseWorking={working}\tevent={event}')

        def link(turn, producer, host):
            return f'CSC_MILESTONE_SERVICE_LINK\t{turn}\t1\t2\t3\t4\t{producer}\t{host}'

        def loss(turn):
            return (f'CSC_QUARTER_WATCH_SUPPLIER_LOSS\tturn={turn}\tplayer=1\tquarter=90\t'
                    'supplier=91\tclass=base\tlastDeposit=true\tlastWorking=true\townerAfter=1\tdistrict=5')

        with TemporaryDirectory() as name:
            root = Path(name)
            (root/'source.json').write_text(json.dumps(dict(original_ai=[1], map_signature=[74])))
            (root/'protocol.json').write_text(json.dumps(dict(turn=250)))
            (root/'Lua.log').write_text('\n'.join([
                site(15, 11, 0), site(20, 11, 1, 'loaded'), loss(21),
                site(45, 12, 1), link(46, 12, 55), link(46, 12, 56), link(144, 12, 55),
                link(145, 12, 55), site(160, 13, 1, 'ownership-change'), loss(171),
            ]))
            result = base_loss_cohort(root)
            self.assertEqual(result['supplied_foundations'], 2)
            self.assertEqual([x['producer_id'] for x in result['first_loss_cases']], ['11'])
            groups = result['first_100_turns_by_readiness']
            self.assertEqual(groups['Q_nonworking']['lost_last_base'], 1)
            self.assertEqual(groups['Q_nonworking']['turns_with_service'], 0)
            self.assertEqual(groups['Q_working']['turns_with_service'], 2)
            self.assertEqual(groups['Q_working']['lost_last_base'], 0)
            early = base_loss_cohort(root, through=143)
            self.assertNotIn('Q_working', early['first_100_turns_by_readiness'])
