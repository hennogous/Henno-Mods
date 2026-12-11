import unittest

from lite_chain_funnel import describe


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
