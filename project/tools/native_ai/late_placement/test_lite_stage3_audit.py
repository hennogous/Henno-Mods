from unittest import TestCase

from lite_stage3_audit import bottleneck, summarize


class PhysicalPairs(TestCase):
    def test_distinguish_blocked_hosts_from_building_and_supplier_work(self):
        q = dict(complete=False,ready=False,materials=[],producers=[],customer_hosts=[])
        def step(ready='true',buyer='2'):
            return bottleneck(q,'9','2',ready,buyer)
        self.assertEqual(step('false'),'host_status_unknown')
        q['customer_hosts']=[['9','SITE','false','false']]
        self.assertEqual(step('false'),'both_unfinished')
        q['complete']=True
        self.assertEqual(step('false'),'customer_unfinished')
        self.assertEqual(step(),'customer_unfinished')
        q['customer_hosts'][0][2]='true'
        self.assertEqual(step(),'district_damage')
        q['ready']=True
        self.assertEqual(step(),'no_base')
        q['materials']=[['5','BASE','FLAX','false']]
        self.assertEqual(step(),'inactive_base')
        q['materials'][0][3]='true'
        self.assertEqual(step(),'needs_seller')
        self.assertEqual(step(buyer='0'),'needs_both')
        q['producers']=[['2','MILL','1']]
        self.assertEqual(step(),'building_damage')
        q['producers'][0][2]='2'
        self.assertEqual(step(buyer='0'),'needs_buyer')
        self.assertEqual(step(),'equipped')

    def test_owner_stage_and_reused_tiles(self):
        hub = ['102', '3', 'DISTRICT_COMMERCIAL_HUB', 'true', '2']
        q = dict(profile='BAKERS', player=2, plot=101, ready=True, materials=[],
                 producers=[['3', 'BAKERY', '2']], customers=[hub])
        losses = [dict(player=2, quarter_plot=101, supplier_plot=102, cause='DISTRICT_WONDER')]
        samples = [q, q, dict(q, player=3), dict(q, profile='TAILORS', plot=104)]
        self.assertEqual(summarize(samples, losses), dict(absent=2, last_base_lost=1,
                                                         other_at_loss_DISTRICT_WONDER=1))
        active = dict(q, materials=[['99', 'BASE', 'WHEAT', 'true']])
        self.assertEqual(summarize([q, active, q], losses), dict(operating=1))
        self.assertEqual(summarize([q, dict(active, producers=[])], losses), dict(buildings=1))
