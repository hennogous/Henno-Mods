"""Reproduce the two native reservation outcomes seen on the Workshop maps."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai_lite_harvest_records import harvest_jobs


class HarvestJobs(unittest.TestCase):
    def test_missing_unit_requires_a_clear_at_this_loss_and_no_other_order(self):
        from ai_lite_harvest_records import additional_clears, clear_orders
        import gzip
        prefix='186, 1, Seek Civic Boost CIVIC_ENVIRONMENTALISM, Build City Improvement, '
        rows=[prefix+tail for tail in ('SUCCESS, Reserve Plot, Reserving plot 52 11',
                                      'FAILURE, Check Plot, Plot 52 11: Clear',
                                      'SUCCESS, Move Unit, Moving unit to 52 11',
                                      'SUCCESS, Clear Plot, Clearing with 8323099')]
        self.assertIn((186,1,866),clear_orders(rows,74))
        for bad in (rows[-1].replace('8323099','-1'),rows[-1].replace('186,','187,'),
                    rows[-1].replace('SUCCESS','FAILURE'),rows[-1].replace(' 1,',' 2,')):
            self.assertFalse(clear_orders(rows[:-1]+[bad],74))
        self.assertFalse(clear_orders(rows+rows[:-1]+[rows[-1].replace('8323099','4')],74))
        loss=dict(turn=187,key=(1,865,'id'),supplier=866,cause='resource_changed_or_removed',
                  material='base',operated=True)
        with TemporaryDirectory() as temp:
            path=Path(temp)/'jobs.gz'
            self.assertIsNone(additional_clears(path,74,[loss]))
            with gzip.open(path,'wt') as f:
                f.write('\n'.join(rows))
            found=additional_clears(path,74,[loss,dict(loss,cause='harvest'),
                                             dict(loss,turn=188),dict(loss,supplier=940)])
            self.assertEqual([x['worker'] for x in found],[8323099])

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
