"""Offline checks for the fixed-window CSC performance comparison."""
import unittest

from core_replay_results import census, contrast, fingerprints, parse_timers
from notification_replay_audit import check_alerts


class ReplayChecks(unittest.TestCase):
    def test_notification_witness_checks_both_delivery_and_reloads(self):
        log = 'CSC_ALERT_LIVE\t225\t0\t12\t3\t2\t1\t1\n'
        receipt = 'CSC_ALERT_CENSUS\ttrue\t144,40,0,12,0,12,12,80'
        self.assertEqual(check_alerts(log, receipt, 1)['sent'], 2)
        for events, evidence in [('', receipt), (log[:-2] + '0', receipt),
                                 (log, receipt.replace('12,0', '12,1')),
                                 (log, receipt.replace('40,0', '40,1'))]:
            with self.assertRaises(ValueError):
                check_alerts(events, evidence, 1)

    def test_optional_watcher_rows_and_shared_facts(self):
        common = ['QUARTER\tBAKERS\t2\t5\t120\ttrue']
        rich = ['ADJACENCY\tBAKERS\t2\t5\t120\t1\t1\t1\t1'] + common
        self.assertEqual(fingerprints(common)['common_sha256'], fingerprints(rich)['common_sha256'])
        self.assertNotEqual(fingerprints(common)['census_sha256'], fingerprints(rich)['census_sha256'])
        with self.assertRaises(ValueError):
            fingerprints(rich + ['QUARTER\tBAKERS\t2\t8\t155\tfalse'])

    def test_only_the_requested_census_counts(self):
        text = ('CSC_ENDPOINT_CITY\tfirst\nCSC_ENDPOINT_END\t225\t1\n'
                'CSC_ENDPOINT_CITY\tsecond\nCSC_ENDPOINT_END\t230\t1\n')
        self.assertEqual(census(text, 230), ['CITY\tsecond'])
        with self.assertRaises(ValueError):
            census(text.replace('230\t1', '230\t2'), 230)

    def test_same_handler_across_blocks_and_observer_accounting(self):
        text = ('CSC_CORE_PROFILE\t225\tadjacency.Resource\t7\t4.0\t1.5\n'
                'CSC_CORE_PROFILE\t230\tadjacency.Resource\t12\t6.0\t1.0\n'
                'CSC_CORE_PROFILE\t225\tcensus\t1\t0.2\t0.2\n'
                'CSC_CORE_PROFILE\t230\twatch\t8\t0.3\t0.1\n')
        rows = ''.join(f'CSC_SERVICE_OBSERVER_SECONDS\t{t}\t0.1\n' for t in range(221, 231))
        result = parse_timers(text + rows, 220, 230)
        self.assertEqual(result['per_turn']['adjacency'], 1.0)
        self.assertEqual(result['max_callback']['adjacency.Resource'], 1.5)
        self.assertEqual(result['calls']['adjacency.Resource'], 19)
        self.assertAlmostEqual(result['reader_seconds_per_turn'], 0.15)
        with self.assertRaises(ValueError):
            parse_timers(text + text, 220, 230)
        with self.assertRaises(ValueError):
            parse_timers(text + rows.split('\n', 1)[1], 220, 230)
        with self.assertRaises(ValueError):
            parse_timers(text, 220, 235)

    def test_only_common_turns_of_the_same_save(self):
        left = dict(protocol=dict(save='abc', mode='stock', start=220, end=230),
                    census_sha256='1', common_sha256='a', clean={221: 2, 222: 4, 224: 20})
        right = dict(left, census_sha256='2', common_sha256='b', clean={221: 1, 224: 14, 228: 50})
        result = contrast(left, right)
        self.assertFalse(result['endpoint_equal'])
        self.assertEqual(result['turns'], [221, 224])
        self.assertEqual(result['all']['delta']['mean'], 3.5)
        self.assertEqual(result['interior']['delta']['mean'], 1)
        self.assertEqual(result['return']['delta']['mean'], 6)
        right['protocol'] = dict(left['protocol'], save='different')
        with self.assertRaises(ValueError):
            contrast(left, right)
