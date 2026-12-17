"""Verify the district decision clock independently of the Quarter's city."""
import tempfile
import unittest
from pathlib import Path

from lite_supplier_contracts import district_losses, prospective, trace, unsupplied


class SupplierContracts(unittest.TestCase):
    def test_follow_only_the_current_layout_with_one_deposit_before_foundation(self):
        types=['CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType=Q\tindex=40',
               'CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType=H\tindex=4']
        supply='CSC_LIGHT_PLAN_SUPPLY\t12\t1\t2\tQ\t80\t81\t-1'
        plan='CSC_LITE_EXCHANGE\t12\t1\t2\t11\t2\t40\t80\t4\t79\t81\t44\tlayout'
        loss='CSC_QUARTER_WATCH_OTHER_DISTRICT\tturn=14\tplayer=1\tcity=3\tplot=81\tdistrict=4\tevent=foundation'
        start='CSC_QUARTER_WATCH_SITE\tturn=16\tplayer=1\tcity=2\tplot=80\tdistrict=40\tevent=foundation'
        def cases(*events):
            return list(prospective(types+list(events),{1}))
        row,=cases(supply,plan,loss,start)
        self.assertEqual((row['cause'],row['later'],row['same_plot']),('H',(16,80),True))
        harvest='CSC_QUARTER_WATCH_HARVEST\tturn=13\tplayer=1\tplot=81'
        row,=cases(supply,plan,harvest,loss,start.replace('plot=80','plot=90'))
        self.assertEqual((row['cause'],row['same_plot']),('harvest',False))
        self.assertEqual(cases(supply,plan,start,loss),[])
        self.assertEqual(cases(supply,plan,'CSC_LITE_EXCHANGE_END\t13\t1\t2',loss),[])
        self.assertEqual(cases(supply,plan,plan.replace('layout','customer'),loss),[])
        self.assertEqual(cases(supply.replace('81','-1'),plan,loss),[])
        self.assertEqual(cases(supply,plan,loss.replace('turn=14','turn=25')),[])

    def test_limit_to_winning_request_and_keep_same_turn_separate(self):
        q='DISTRICT_CSC_A_QUARTER'
        lines=[
            f'CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType={q}\tindex=40',
            f'CSC_FLOOR_REVIEW\t15\t1\t2\t{q}\t4\t1\tfalse\t80\tP_RIVER',
            f'CSC_LIGHT_PLAN_SUPPLY\t15\t1\t2\t{q}\t80\t81\t-1',
            'CSC_LIGHT_PLAN_SUPPLY\t15\t1\t2\tB\t80\t81\t-1',
            'CSC_LIGHT_PLAN_SUPPLY\t15\t1\t2\tC\t80\t81\t-1',
            'CSC_FLOOR_REVIEW\t16\t1\t2\tC\t4\t0\ttrue\t-1\t-',
            'CSC_LIGHT_PLAN_SUPPLY\t5\t1\t2\tD\t80\t81\t-1',
            'CSC_LIGHT_PLAN_SUPPLY\t18\t1\t2\tE\t80\t81\t-1',
            f'CSC_LITE_NO_BASE\t17\t1\t2\t{q}',
            f'CSC_FLOOR_REVIEW\t17\t1\t2\t{q}\t4\t0\ttrue\t-1\t-',
            f'CSC_FLOOR_REVIEW\t18\t1\t2\t{q}\t5\t1\tfalse\t82\tP_RIVER',
            f'CSC_QUARTER_WATCH_SITE\tturn=20\tplayer=1\tcity=2\tplot=80\tdistrictID=9'
            f'\tquarterType={q}\tdistrict=40\tbase=0\tspec=0\tevent=foundation']
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/'source.json').write_text('{"original_ai":[1]}')
            (folder/'Lua.log').write_text('\n'.join('X: '+r for r in lines))
            (folder/'AI_CityBuild.csv').write_text(
                f'15,1,LOC_NAME,,CONTRACT 3,SUBMITTED,,,{q},VALUE 505,Build City District\n'
                f'17,1,LOC_NAME,,CONTRACT 5,SUBMITTED,,,{q},VALUE 500,Build City District\n'
                f'20,1,LOC_NAME,,,{q},Build City District,CONTRACT 5\n')
            row,=unsupplied(folder)
            self.assertEqual((row['prior_screen'],row['screen'],row['bid']),('target','no_base',17))
            self.assertTrue(row['same_turn'])
            self.assertIsNone(row['proposed'])
            self.assertEqual(row['other_plans'],[dict(industry='B',turn=15,plot=80,same_tile=True)])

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
