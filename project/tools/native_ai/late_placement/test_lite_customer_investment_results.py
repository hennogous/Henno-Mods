"""Keep district nomination, exact placement and completion separate."""
import tempfile
import unittest
from pathlib import Path

from lite_customer_investment_results import opportunities


class CustomerOpportunity(unittest.TestCase):
    def cases(self,events,city='CITY'):
        lines=['X: CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType=HOST\tindex=2',
               f'X: CSC_VOCAB_SITE\t50\t1\t2\tLOC_{city}\tQ']
        for t,plot in events:
            lines.append(f'X: CSC_LITE_CUSTOMER_INVESTMENT\t{t}\t1\t2\tHOST\t{plot}\tavailable\tworking_supply')
        for t,phase,did,complete in [(88,'foundation',11,'false'),(90,'completion',12,'true')]:
            lines.append(f'X: CSC_QUARTER_WATCH_OTHER_DISTRICT\tcity=2\tcomplete={complete}\tdistrict=2'
                         f'\tdistrictID={did}\tevent={phase}\tplayer=1\tplot=33\tturn={t}')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'Lua.log').write_text('\n'.join(lines).replace('HOST','DISTRICT_HOST'))
            (root/'AI_CityBuild.csv').write_text(
                '79, 1, LOC_CITY, , CONTRACT 44, SUBMITTED, NO_UNIT, NO_BUILDING, DISTRICT_HOST, VALUE 10, Build City District\n')
            return list(opportunities(root))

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
