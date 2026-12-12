import unittest

from lite_first_work_windows import classify, windows


class FirstWorkWindows(unittest.TestCase):
    def test_distinct_renewals_and_turn_boundaries(self):
        begin = 'CSC_TEST_FOUNDATION_BEGIN\t{} 1 4 MILL 29 32 {} false'
        offers = list(windows([begin.format(20, 2), 'CSC_TEST_FOUNDATION_END\t25 1 4 MILL 29 32',
                               begin.format(36, 3), 'CSC_TEST_FOUNDATION_END\t80 1 4 MILL 29 32'], 75))
        self.assertEqual([(o['start'], o['end'], o['unlocked_at_start']) for o in offers],
                         [(20, 25, False), (36, None, True)])
        foundation = dict(city='CITY', kind='QUARTER', released=None, finished=None, first_production=33)
        requests = [(20, 'QUARTER'), (21, 'HUB'), (22, 'QUARTER'), (25, 'CAMPUS'), (37, 'HUB')]
        first = classify(offers[0], foundation, requests, 75)
        self.assertEqual(first['same_district'], [(22, 'QUARTER')])
        self.assertEqual(first['other_districts'], [(21, 'HUB')])
        self.assertEqual(first['boundary'], [(20, 'QUARTER'), (25, 'CAMPUS')])
        self.assertFalse(first['prior_work'])
        self.assertTrue(classify(offers[1], foundation, requests, 75)['prior_work'])

    def test_clip_before_release_or_replacement(self):
        offer = dict(start=10, end=None)
        f = dict(city='CITY', kind='QUARTER', released=20, finished=None, first_production=None)
        requests = [(15, 'QUARTER'), (20, 'QUARTER'), (25, 'QUARTER')]
        self.assertEqual(classify(offer, f, requests, 75)['same_district'], [(15, 'QUARTER')])
        self.assertEqual(classify(offer, f, requests, 75, replacement=14)['same_district'], [])
