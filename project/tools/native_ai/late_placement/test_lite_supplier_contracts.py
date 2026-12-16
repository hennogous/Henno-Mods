"""Verify the district decision clock independently of the Quarter's city."""
import tempfile
import unittest
from pathlib import Path

from lite_supplier_contracts import district_losses, trace


class SupplierContracts(unittest.TestCase):
    def test_keep_first_loss_including_simultaneous_decisions(self):
        quarter = {1: dict(base=1), 2: dict(base=0)}
        first = dict(turn=5, cause='DISTRICT_CAMPUS', material='base', key=1)
        other = dict(first, cause='DISTRICT_HOLY_SITE')
        losses = [dict(first, turn=8), first, other, dict(first, key=2)]
        self.assertEqual(list(district_losses(quarter, losses)), [first, other])
        losses.append(dict(first, turn=3, cause='harvest'))
        self.assertEqual(list(district_losses(quarter, losses)), [])

    def test_link_district_owners_review_to_winning_contract(self):
        # City 3 supplies the Quarter. City 7 founds the competing district.
        # Exclude reviews on the two turns where the callback order matters.
        rows = [
            'CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType=DISTRICT_CSC_A_QUARTER\tindex=40',
            'CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType=DISTRICT_CAMPUS\tindex=2',
            'CSC_QUARTER_WATCH_SITE\tturn=50\tplayer=1\tcity=3\tplot=80\tdistrictID=21'
            '\tquarterType=DISTRICT_CSC_A_QUARTER\tdistrict=40\tbase=1\tspec=0\tevent=foundation',
            'CSC_VOCAB_SITE\t51\t1\t7\tLOC_NAME',
            'CSC_LOCAL_CUE_REVIEW\t50\t1\t7',
            'CSC_LOCAL_CUE_REVIEW\t52\t1\t7',
            'CSC_LOCAL_CUE_REVIEW\t53\t1\t3',
            'CSC_LOCAL_CUE_REVIEW\t54\t1\t7',
            'CSC_LITE_EXACT_SUPPLIER_GUARD\t52\t1\t7\tDISTRICT_THEATER\t81\t-1\tP',
            'CSC_LITE_GUARD_SEARCH\t54\t1\t7\tDISTRICT_CAMPUS\t81',
            'CSC_QUARTER_WATCH_OTHER_DISTRICT\tturn=56\tplayer=1\tplot=81\tcity=7'
            '\tdistrict=2\tdistrictID=33\tevent=foundation',
            'CSC_QUARTER_WATCH_SUPPLIER_LOSS\tplayer=1\tturn=57\tquarter=80\tsupplier=81'
            '\tclass=base\tlastDeposit=true\tlastWorking=false\tdistrict=2\townerAfter=1',
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/'source.json').write_text('{"original_ai":[1]}')
            (path/'Lua.log').write_text('\n'.join('X: '+r for r in rows))
            (path/'AI_CityBuild.csv').write_text(
                '54,1,LOC_NAME,,CONTRACT 5,SUBMITTED,,,DISTRICT_CAMPUS,VALUE 505,Build City District\n'
                '56,1,LOC_NAME,,,DISTRICT_CAMPUS,Build City District,CONTRACT 5\n')
            row, = trace(path)
            self.assertEqual((row['city'], row['review'], row['bid'], row['start']), (7, 52, 54, 56))
            self.assertEqual(row['same_host'], [])
            self.assertEqual(row['other_exact'][0][1], 'DISTRICT_THEATER')
