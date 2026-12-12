import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lite_resume_results import follow, summary


class FirstWork(unittest.TestCase):
    def follow_site(self,extra='',competing_owner=False):
        quarter='DISTRICT_CSC_TAILORS_QUARTER'
        name='LOC_CITY_NAME_TEST'
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/'source.json').write_text(json.dumps(dict(original_ai=[1],map_signature=[10,20])))
            (path/'Lua.log').write_text(
                f'RH_m028: K243 T20 P1 {name} {quarter}~00c~5,2~1ig~1/2\n'
                f'CSC_LITE_RESUME_INTEREST\t23\t1\t99\t{quarter}\n'
                f'CSC_LIGHT_STRATEGY_QUERY\t23\t1\t{quarter}\n'+extra)
            before=f'21, 1, {name}, , CONTRACT 23, SUBMITTED, NO_UNIT, NO_BUILDING, {quarter}, VALUE 834.0\n'
            after=before.replace('21, 1,','28, 1,')
            (path/'AI_CityBuild.csv').write_text(before+after+(before.replace('21, 1,','34, 3,') if competing_owner else ''))
            (path/'City_BuildQueue.csv').write_text(f'23, {name}, 5, UNIT_BUILDER\n'*2+
                                                    f'30, {name}, 9, {quarter}\n')
            site=dict(player='1',city='99',district=quarter,turn=20,plot=25,district_id='300',
                      rhai5_winner=dict(city_name=name,turn=20))
            with patch('lite_resume_results.placement_results',return_value={'foundations':[site]}):
                return list(follow(path))

    def test_release_stops_both_contract_and_production_attribution(self):
        rows=self.follow_site('RH_m028: K232 T27 P1 LOC_CITY_NAME_TEST DISTRICT_CSC_TAILORS_QUARTER'
                              '~00c~5,2~1cl~7~1cm~ DISTRICT_HOLY_SITE\n')
        self.assertEqual(len(rows),1)
        row=rows[0]
        self.assertTrue(row['prior'] and row['queried'])
        self.assertFalse(row['submitted'])
        self.assertIsNone(row['first_production'])
        self.assertEqual(row['competing_turns'],1)
        self.assertEqual(summary(rows)['cut_short12'],1)

    def test_unambiguous_name_and_real_completion(self):
        self.assertEqual(self.follow_site(competing_owner=True),[])
        rows=self.follow_site('CSC_QUARTER_WATCH_SITE\tturn=33\tplot=25\tdistrictID=300\t'
                              'event=completion\tplayer=1\n')
        result=summary(rows)
        self.assertEqual((result['renewed'],result['started12'],result['completed35']),(1,1,1))
