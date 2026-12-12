"""The supplier log identifies a plot, but a Service belongs to one district."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from service_proxy_results import base_loss_cohort


class FoundationReadiness(TestCase):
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
