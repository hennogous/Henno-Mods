"""Pin log order, unique owners and the T250 turn-start cut-off."""
import unittest

from lite_building_windows import follow, granary_context, offers, summary


def request(t=170):
    return [str(t), '1', 'A', '', 'CONTRACT 5', 'SUBMITTED', 'NO_UNIT',
            'BUILDING_B', 'NO_DISTRICT', 'VALUE 10569.0', 'Build City Building']


def pick(t=170, item='BUILDING_W', name='A'):
    return [str(t), '1', name, '', '', item, 'Build City Building', 'CONTRACT 5']


class TestWindows(unittest.TestCase):
    def setUp(self):
        self.offer = dict(turn=169, player=1, city=2, name='A', item='BUILDING_B')

    def test_promotion_and_slot_move_count_once(self):
        rows = list(offers([
            'Lua: CSC_LITE_SECOND_READY_BUILDING\t160\t300\tBUILDING_B',
            'CSC_LOCAL_CUE_REVIEW\t160\t1\t2\t1\t0',
            'CSC_VOCAB_SITE\t169\t1\t2\tA\tDISTRICT_MARKET',
            'CSC_LITE_TRADE_GRADE\t169\t300\tBUILDING_B\t2',
            'CSC_LITE_READY_PRODUCER\t169\t300\t300\tBUILDING_B',
            'CSC_LITE_SECOND_READY_BUILDING\t169\t300\t-',
            'CSC_LOCAL_CUE_REVIEW\t169\t1\t2\t1\t1',
        ]))
        self.assertEqual(rows, [dict(self.offer, turn=160, close=169, center=300)])

    def test_prepared_offer_uses_its_own_queue_before_another_city_review(self):
        rows = list(offers([
            'CSC_LITE_TRADE_GRADE\t138\t300\tBUILDING_B\t1\t1\t2',
            'CSC_LOCAL_CUE_REVIEW\t138\t1\t3\t1\t0',
            'CSC_VOCAB_SITE\t139\t1\t2\tA\tDISTRICT_MARKET',
            'CSC_LITE_TRADE_GRADE\t139\t300\tBUILDING_B\t2\t1\t2',
            'CSC_LITE_READY_PRODUCER\t139\t300\t300\tBUILDING_B',
            'CSC_LOCAL_CUE_REVIEW\t139\t1\t2\t1\t0',
            'CSC_LITE_TRADE_GRADE\t140\t500\tBUILDING_X\t1\t4\t6',
        ]))
        self.assertEqual(rows[0],dict(self.offer,turn=138,close=139,center=300))
        self.assertEqual((rows[1]['player'],rows[1]['city']), (4,6))

    def test_only_earlier_row_on_same_turn(self):
        for events, count in (([pick(), request()], 1), ([request(), pick()], 0),
                              ([pick(169), request()], 0)):
            data = list(follow([self.offer], events, []))
            self.assertEqual(summary(data)['other_choice_before_first_submission'], count)

    def test_default_order_and_physical_queue(self):
        row = ['171', 'A', '12.3', 'BUILDING_B', '12.3', '40', '0']
        order = ['170', '1', 'A', '', '', 'BUILDING_B', 'Default Specialization']
        trial = list(follow([self.offer], [order], [row]))[0]
        self.assertEqual((trial['bid'], trial['selected'], trial['spending']), (None, 170, 171))
        other = ['189', '2', 'A', '', '', 'UNIT_BUILDER']
        trial = list(follow([self.offer], [order, other], [row]))[0]
        self.assertFalse(trial['queue_known'])
        self.assertIsNone(trial['spending'])

    def test_purchase_needs_the_contract(self):
        order = pick(172, 'BUILDING_B', 'PURCHASE')
        trial = list(follow([self.offer], [request(), order], []))[0]
        self.assertEqual((trial['spending'], trial['method']), (172, 'purchase'))
        order[7] = 'CONTRACT 6'
        self.assertIsNone(list(follow([self.offer], [request(), order], []))[0]['spending'])

    def test_censor_late_reviews(self):
        rows = list(follow([dict(self.offer, turn=t) for t in (239, 240)], [pick(244)], []))
        self.assertEqual(summary(rows)['offers_with_ten_turns'], 1)

    def test_incomplete_review_rejected(self):
        with self.assertRaises(ValueError):
            list(offers(['CSC_LITE_TRADE_GRADE\t162\t300\tBUILDING_B\t2']))

    def test_match_original_district_across_cities(self):
        source = ('CSC_QUARTER_WATCH_SITE\tquarterType=DISTRICT_CSC_BAKERS_QUARTER'
                  '\tplayer=1\tplot=211\tdistrictID={id}\tturn={t}\tevent={event}\tcomplete={done}')
        rows = [dict(self.offer, center=300, item='BUILDING_GRANARY')]
        granary_context(rows, [source.format(id=2,t=140,event='foundation',done='false'),
                               source.format(id=3,t=170,event='completion',done='true')], {300:[211]})
        self.assertEqual(rows[0]['bakers'],'foundation')
        self.assertIsNone(rows[0]['quarter_completed'])
