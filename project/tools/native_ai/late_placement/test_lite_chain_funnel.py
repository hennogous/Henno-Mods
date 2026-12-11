import unittest
from pathlib import Path
from unittest.mock import patch

from lite_chain_funnel import describe, supplied_stage_four_sites


class PhysicalLinks(unittest.TestCase):
    def test_requirements_change_with_stage_and_best_host_can_supply_the_buyer(self):
        q=dict(complete=True,ready=True,materials=[['4','BASE','FLAX','true'],['5','SPEC','COTTON','false']],
               producers=[['3','WORKSHOP','2'],['4','ATELIER','2']],sales=[],
               customers=[['10','3','DISTRICT_A','true','0'],['11','3','DISTRICT_B','true','2'],
                          ['12','4','DISTRICT_C','true','2']],
               customer_hosts=[[str(i),'DISTRICT_'+name,'true','false'] for i,name in ((10,'A'),(11,'B'),(12,'C'))])
        self.assertEqual(describe(q,3)[1],[])
        self.assertEqual(describe(q,4)[1],['improvement'])
        q['materials'][1][-1]='true'
        self.assertEqual(describe(q,4)[1],[])
        q['producers'][1][-1]='1'
        self.assertEqual(describe(q,4)[1],['producer'])

    def test_stage_four_links_must_coexist_at_the_same_census(self):
        quarter = dict(player=1, plot=40, complete=True, ready=True, sales=[],
                       producers=[['4','ATELIER','2']], customers=[], customer_hosts=[],
                       materials=[['4','BASE','FLAX','true'],['5','SPEC','COTTON','true']])
        later = dict(quarter, materials=quarter['materials'][:1],
                     customers=[['12','4','DISTRICT_C','true','2']],
                     customer_hosts=[['12','DISTRICT_C','true','false']])
        with patch('lite_chain_funnel.load', return_value={'original_ai':[1]}), \
                patch('lite_chain_funnel.quarter_rows', side_effect=[[quarter], [quarter], [later]]):
            counts = supplied_stage_four_sites([Path('trial')], [25, 50, 75])
        self.assertEqual(counts['operating'], 1)
        self.assertEqual(counts['both_working'], 1)
        self.assertEqual(counts['supplied_with_host'], 0)
        self.assertEqual(counts['physical_exchange'], 0)
