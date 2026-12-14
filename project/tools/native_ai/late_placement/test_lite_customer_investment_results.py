"""Keep district nomination, exact placement and completion separate."""
import json
import tempfile
import unittest
from pathlib import Path

from lite_customer_investment_results import opportunities


class CustomerOpportunity(unittest.TestCase):
    def cases(self,events,city='CITY',forecasts=(),resumed=False):
        lines=['X: CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType=HOST\tindex=2',
               f'X: CSC_VOCAB_SITE\t50\t1\t2\tLOC_{city}\tQ']
        for t,plot in events:
            lines.append(f'X: CSC_LITE_CUSTOMER_INVESTMENT\t{t}\t1\t2\tHOST\t{plot}\tavailable\tworking_supply')
        for t,plot in forecasts:
            lines.append(f'X: CSC_LITE_FUTURE_BUYER\t{t}\t1\t2\t{plot}\tCUSTOMER')
        for t,phase,did,complete in [(88,'foundation',11,'false'),(90,'completion',12,'true')]:
            lines.append(f'X: CSC_QUARTER_WATCH_OTHER_DISTRICT\tcity=2\tcomplete={complete}\tdistrict=2'
                         f'\tdistrictID={did}\tevent={phase}\tplayer=1\tplot=33\tturn={t}')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'Lua.log').write_text('\n'.join(lines).replace('HOST','DISTRICT_HOST'))
            (root/'AI_CityBuild.csv').write_text(
                '79, 1, LOC_CITY, , CONTRACT 44, SUBMITTED, NO_UNIT, NO_BUILDING, DISTRICT_HOST, VALUE 10, Build City District\n')
            if resumed:
                arm=root/'tail'
                arm.mkdir()
                (arm/'resumed.json').write_text(json.dumps({'prior':str(root/'prefix'),'turn':79}))
                prefix=root/'prefix'
                prefix.mkdir()
                row=(root/'AI_CityBuild.csv').read_text()
                (prefix/'AI_CityBuild.csv').write_text(row.replace('79,','77,')+row)
                (arm/'AI_CityBuild.csv').write_text(row)
                (arm/'Lua.log').write_text((root/'Lua.log').read_text())
                return list(opportunities(arm))
            return list(opportunities(root))

    def test_resume_retains_prior_contracts_and_counts_the_boundary_once(self):
        row,=self.cases([(70,22),(77,33)],resumed=True)
        self.assertEqual([x[0] for x in row['contracts']],[77,79])

    def test_founded_elsewhere_and_unrelated_completion(self):
        row,=self.cases([(70,22),(77,22),(95,33)])
        self.assertTrue(row['submitted'])
        self.assertEqual(row['foundation'],88)
        self.assertFalse(row['exact'])
        self.assertIsNone(row['completion'])

    def test_revised_target_and_no_contract(self):
        row,=self.cases([(70,22),(77,33)],city='OTHER')
        self.assertTrue(row['exact'])
        self.assertFalse(row['submitted'])

    def test_two_callbacks_in_one_turn_are_one_opportunity(self):
        self.assertEqual(self.cases([(70,22),(70,33)]),[])

    def test_retargeted_or_post_contract_buyer(self):
        events=[(70,22),(77,33),(81,33)]
        row,=self.cases(events,forecasts=[(77,22),(81,33)])
        self.assertEqual(row['future_buyers'],[(81,33,'CUSTOMER')])
        self.assertTrue(row['submitted'])
        self.assertIsNone(row['submitted_from_offer'])
        row,=self.cases(events,forecasts=[(77,33)])
        self.assertEqual(row['submitted_from_offer'],79)
