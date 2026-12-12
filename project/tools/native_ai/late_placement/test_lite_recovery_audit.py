import unittest

from lite_recovery_audit import history, classify, summarize


class RecoveryAudit(unittest.TestCase):
    def setUp(self):
        # The opening graph has an edge across the wrap seam.
        self.map = dict(width=5,plots=[dict(index=i,neighbors=[(i-1)%5,(i+1)%5]) for i in range(5)])
        self.log = ['CSC_QUARTER_WATCH_SITE\tplayer=2\tdistrictID=100\tplot=4\tturn=39',
                    '[RH_N3] TARGET T198 P3 -> (0,0) city | blast 1',
                    '[RH_N3] TARGET T198 P3 -> (0,0) duplicate | blast 1']
        self.episode = dict(player=2,producer='100',first_inactive=199,last_inactive=213,resumed=214)
        district = dict(complete=True,ready=False,materials=[['3','BASE','WHEAT','true']])
        self.snap = {200:{(2,4):district}}

    def check(self):
        return classify(self.episode,history(self.log,self.map),self.snap)

    def test_one_link_disrupted_across_seam(self):
        obs = self.check()
        self.assertEqual((obs['state'],obs['base'],obs['turns']),('pillaged','working',15))
        self.assertEqual(summarize([obs])['overlapping_pillage'],1)
        self.snap[200][2,4]['ready'] = True
        self.assertEqual(summarize([self.check()])['overlapping_pillage'],0)

    def test_no_assumption_about_missing_extent_or_old_and_own_events(self):
        self.log[1:] = ['[RH_N3] TARGET T199 P3 -> (4,0) city only',
                        '[RH_N3] TARGET T197 P3 -> (4,0) city | blast 1',
                        '[RH_N3] TARGET T199 P2 -> (4,0) city | blast 1']
        self.assertFalse(self.check()['marker'])

    def test_same_tile_replaced_or_recovered_before_census(self):
        self.log.append('CSC_QUARTER_WATCH_SITE\tplayer=2\tdistrictID=200\tplot=4\tturn=200')
        self.assertEqual(self.check()['state'],'identity_changed')
        self.episode.update(last_inactive=199,resumed=200)
        self.assertEqual(self.check()['state'],'between_censuses')
