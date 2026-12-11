import unittest

from lite_layout_replay import describe_replay


class LayoutReplayTest(unittest.TestCase):
    def test_compare_observed_choice_with_last_preceding_state(self):
        case = [1, 7, 'TAILORS', 11, 124]
        review = 'CSC_LAYOUT_REVIEW\t119\t1\t7\tTAILORS\t11\t1\ttrue\t2\t73\t11\t12'
        survey = 'PlotInfo: CSC_LAYOUT_SITE\t120\t1\t7\tTAILORS\t11\t1\t7\t-1\ttrue\t12:1\t\t11\t45\t3'
        start = 'CSC_QUARTER_WATCH_SITE\tplayer=1\tcity=7\tquarterType=TAILORS\tevent=foundation\tturn=121\tplot=15'
        log = '\n'.join([review, survey, start, review.replace('119', '121')])
        row, = describe_replay(log, [case])
        self.assertEqual(row['original'], [124,11])
        self.assertEqual(row['replay'], [(121,15)])
        self.assertEqual((row['survey_turn'],row['review_turn']), (120,119))
        self.assertEqual(row['survey'][0]['specialty'], '')
        self.assertEqual(row['review'][0]['alternative_gain'], 12)
