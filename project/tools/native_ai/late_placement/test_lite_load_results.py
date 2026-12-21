"""Verify that load comparisons give each completed pair equal weight."""
import unittest

from lite_load_results import summarize


class LoadComparison(unittest.TestCase):
    def test_isolate_stack_kind_and_unpaired_launches(self):
        def case(mode,label,seconds,stack='csc',kind='save'):
            return dict(stack=stack,kind=kind,label=label,mode=mode,seconds=seconds)
        results = summarize([
            case('off','a',60), case('lite','a',75),
            case('off','b',50), case('lite','b',66),
            case('off','unmatched',160),
            case('off','a',80,kind='fresh'), case('lite','a',96,kind='fresh'),
            case('off','a',130,stack='heavy'), case('lite','a',150,stack='heavy')])
        save = results['csc']['save']
        self.assertEqual(save['unpaired'],['unmatched'])
        self.assertEqual(save['paired_deltas'],dict(a=15,b=16))
        self.assertEqual(save['off'],dict(median=55,maximum=60))
        self.assertEqual(save['delta'],15.5)
        self.assertFalse(save['within_budget'])
        self.assertTrue(results['csc']['fresh']['within_budget'])
        self.assertTrue(results['heavy']['save']['within_budget'])

    def test_reject_duplicate_and_report_incomplete(self):
        row = dict(stack='csc',kind='save',label='a',mode='lite',seconds=30)
        with self.assertRaises(ValueError):
            summarize([row,row])
        self.assertEqual(summarize([row])['csc']['save'],dict(pairs=0,unpaired=['a']))
