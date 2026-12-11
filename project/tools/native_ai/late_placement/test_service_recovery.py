import unittest

from lightweight_results import recovery_episodes, service_cohorts


class ServiceRecovery(unittest.TestCase):
    def test_returning_partner_keeps_its_early_cohort(self):
        readings={2:{'A','B'},3:set(),4:{'A','C'},5:{'C'}}
        intervals={t:(len(active),0) for t,active in readings.items()}
        def result():
            return service_cohorts(set(readings),intervals,readings,start=2,split=3,end=5)
        self.assertEqual(result(),dict(
            first_observed_through_split=dict(links=2,active_at_end=0,late_service_turns=1),
            first_observed_after_split=dict(links=1,active_at_end=1,late_service_turns=2)))
        intervals[2]=(2,1)
        self.assertIsNone(result())
        del readings[2]
        self.assertIsNone(result())

    def test_return_requires_the_same_link_and_unbroken_observation(self):
        link=(2,'BAKERS','2','storekeeper','300','200')
        other=(*link[:-1],'201')
        readings={1:{link},2:set(),3:{other},4:{link,other},5:{other},7:{link},8:set(),9:{link}}
        intervals={t:(len(active),int(t==9)) for t,active in readings.items()}
        events=recovery_episodes(readings,intervals,readings)
        self.assertEqual([(e['first_inactive'],e['last_inactive'],e['resumed']) for e in events],
                         [(2,3,4),(5,5,None),(8,8,None)])
        self.assertTrue(all(e['customer']=='200' and e['producer']=='300' for e in events))
