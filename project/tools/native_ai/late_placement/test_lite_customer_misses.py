"""A repeated failed clue and a later investment can describe one order."""
import unittest

from lite_customer_misses import decisions


class CustomerMissTests(unittest.TestCase):
    def case(self,*lines,turn=20,actual=72,seat=1):
        body = ['CSC_VOCAB_SITE\t1\t1\t3\tLOC_NAME',
                'CSC_QUARTER_WATCH_DISTRICT_INDEX\tindex=8\tdistrictType=HUB',
                'CSC_LITE_CUSTOMER_SEARCH_MISS\t5\t1\t3\tHUB\t68\t1',
                'CSC_LITE_CUSTOMER_SEARCH_MISS\t12\t1\t3\tHUB\t71\t1',*lines,
                f'CSC_QUARTER_WATCH_OTHER_DISTRICT\tplayer={seat}\tcity=3\tdistrict=8\t'
                f'event=foundation\tturn=25\tplot={actual}']
        rows = list(decisions(body,{1},{(1,'LOC_NAME','HUB','b'):{turn}},
                              {(1,'LOC_NAME','HUB',25):{'b'}}))
        self.assertEqual(len(rows),1)
        return rows[0]

    def test_follow_the_winner_and_recheck_eligibility(self):
        r=self.case()
        self.assertEqual((r['misses'],r['plots'],r['last_miss'],r['screen']),(2,2,(12,71),'inspect'))
        self.assertEqual(self.case(actual=71)['screen'],'same_plot')
        self.assertEqual(self.case(turn=5)['screen'],'late')
        self.assertEqual(self.case(turn=12)['last_miss'],(5,68))
        self.assertEqual(self.case(turn=25)['screen'],'older')
        self.assertEqual(self.case(seat=2)['screen'],'no_foundation')
        self.assertEqual(self.case('CSC_READY_YIELD\t15\t1\t4\tLOC_NAME')['screen'],'unknown_request')
        for publisher in ('CSC_LITE_CUSTOMER_INVESTMENT','CSC_LIGHT_CUSTOMER'):
            self.assertEqual(self.case(publisher+'\t16\t1\t3\tHUB\t77')['screen'],'offer_by_request')
            self.assertEqual(self.case(publisher+'\t20\t1\t3\tHUB\t77')['screen'],'inspect')
        self.assertEqual(self.case('CSC_LITE_NATURAL_RIVAL\t17\t1\t3\tHUB\t71\t82')['screen'],'stronger_rival')
        self.assertEqual(self.case('CSC_LITE_NATURAL_RIVAL\t17\t1\t3\tHUB\t68\t82')['screen'],'inspect')
