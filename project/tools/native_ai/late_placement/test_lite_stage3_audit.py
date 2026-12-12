from unittest import TestCase

from lite_stage3_audit import summarize


class PhysicalPairs(TestCase):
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
