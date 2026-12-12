"""Reproduce the two native reservation outcomes seen on the Workshop maps."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai_lite_harvest_records import harvest_jobs


class HarvestJobs(unittest.TestCase):
    def test_exact_unit_location_and_task_are_required(self):
        prefix = '45, 4, Seek Tech Boost TECH_APPRENTICESHIP, Build City Improvement, '
        rows = [prefix + row for row in (
            'READY, Decode Trigger, Improve: IMPROVEMENT_MINE; Value: 2839',
            'SUCCESS, Reserve Plot, Reserving plot 66 35',
            'SUCCESS, Clear Plot, Clearing with 1376256')]
        receipt = (4, 2656, 45, 1376256)
        with TemporaryDirectory() as temp:
            path = Path(temp)/'supplier-AI_Behavior_Trees.csv'
            def read(lines):
                path.write_text('\n'.join(lines), encoding='utf8')
                return harvest_jobs(path, 74, [receipt, receipt])
            for status in ('READY', 'SUCCESS'):
                result = read([rows[0].replace('READY',status), *rows[1:]])
                self.assertEqual(result['operations'], 1)
                self.assertEqual(result['by_improvement'], {'IMPROVEMENT_MINE': 1})
                self.assertEqual(result['cases'][0]['trigger_value'], 2839)
            for before, after in [('TECH_APPRENTICESHIP','TECH_X'), ('66 35','67 35'),
                                  ('1376256','5'), ('SUCCESS, Clear','READY, Clear')]:
                modified = '\n'.join(rows).replace(before,after,1)
                self.assertEqual(read([modified])['by_improvement'], {'unresolved': 1})
            # Multiple Quarters can lose one shared supplier. A second,
            # conflicting trace must not be resolved by arbitrary file order.
            self.assertEqual(read(rows+rows)['operations'], 1)
            self.assertEqual(read(rows + [rows[0].replace('MINE','FARM'),*rows[1:]])[
                'by_improvement'], {'unresolved': 1})

    def test_missing_tree_preserves_the_harvest(self):
        with TemporaryDirectory() as temp:
            result = harvest_jobs(Path(temp)/'missing.csv', 74, [(1, 200, 30, 55)])
            self.assertEqual(result['by_improvement'], {'unresolved': 1})
