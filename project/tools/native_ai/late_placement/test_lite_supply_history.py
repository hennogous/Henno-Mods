"""Small passive-log fixtures for supply follow-up and the two material gates."""
from unittest import TestCase

from lite_supply_history import events, window


def record(kind, **fields):
    return 'CSC_QUARTER_WATCH_' + kind + '\t' + '\t'.join(f'{k}={v}' for k,v in fields.items())


def site(plot=10, turn=10, pid=1, **overrides):
    args = dict(player=pid, plot=plot, districtID=plot+100, turn=turn, base=1, spec=1,
                quarterType='Q', event='foundation')
    return record('SITE', **dict(args, **overrides))


def lost(plot=10, turn=20, **overrides):
    args = dict(player=1, quarter=plot, districtID=plot+100, supplier=11, turn=turn,
                lastDeposit='true', lastWorking='true', ownerAfter=1, district=-1,
                resource='R', resourceAfter='-', pillaged='false', improvementAfter=-1)
    args['class'] = 'base'
    return record('SUPPLIER_LOSS', **dict(args, **overrides))


def back(turn, plot=11, material='base'):
    return record('SUPPLIER_ONLINE', player=1, quarter=10, districtID=110,
                  turn=turn, supplier=plot, **{'class': material})


class InputHistory(TestCase):
    def test_pooled_rates_weight_exposure_and_use_matched_turns(self):
        from lite_supply_comparison import pooled

        def game(exposed, losses, n, seconds):
            sample = dict(exposed=exposed, lost_to_decisions=losses,
                          decision_rate=losses/exposed if exposed else None)
            runs = dict(turns=42, non_storekeeper=20, by_service={}, economy={},
                        turn_seconds=dict(mean=seconds, maximum=seconds+1),
                        cohorts={m:{k:sample for k in ('100','all')} for m in ('base','specialty')})
            return dict(common_popup_free=n, profiles={'control':runs})
        summary = pooled([game(2,1,100,6), game(8,1,150,8)], 'control')
        self.assertEqual(summary['cohorts']['base']['100']['decision_rate'], 0.2)
        self.assertEqual(summary['mean_seconds'], 7.2)
        self.assertEqual(summary['max_seconds'], 9)
        self.assertEqual(summary['non_storekeeper'], 40)
        no_input = pooled([game(0,0,20,10)], 'control')
        self.assertIsNone(no_input['cohorts']['specialty']['all']['decision_rate'])

    def test_decisions_are_distinct_from_affected_quarters_and_natural_losses(self):
        f, losses, _ = events([
            site(), site(12), site(14), site(15, base=0), site(16, turn=152),
            lost(), lost(12), lost(14, supplier=15), lost(15), lost(16, turn=160, district=4),
            record('HARVEST', player=1, plot=11, turn=20)], {1})
        r = window(f, losses, 'base', 250, 100)
        self.assertEqual((r['foundations'], r['started_without'], r['exposed']), (4,1,3))
        self.assertEqual((r['lost'],r['lost_to_decisions'],r['physical_decisions']), (3,2,1))
        self.assertEqual(window(f, losses, 'base', 250)['lost_to_decisions'], 3)

    def test_hundredth_turn_counts_and_a_released_site_starts_over(self):
        f, losses, _ = events([site(), site(12), lost(turn=109, wonderAfter=33),
            lost(12, turn=110, district=4), site(turn=125, pid=2, event='ownership-change'),
            site(turn=150, districtID=999), lost(turn=152, district=4)], {1})
        report = window(f, losses, 'base', 250, 100)
        self.assertEqual(report['by_cause'], {'DISTRICT_WONDER': 1})
        self.assertEqual(report['exposed'], 3)
        self.assertEqual(len(losses), 2)

    def test_restoration_identifies_replacement_and_stops_at_capture(self):
        _, _, gaps = events([site(), lost(lastDeposit='false'), back(22,12), back(25),
            lost(turn=29, lastDeposit='false'), back(31),
            lost(turn=32), site(turn=33, pid=2, event='ownership-change'), back(34)], {1})
        self.assertFalse(gaps[0]['same_plot'])
        self.assertIsNone(gaps[0]['links_interrupted'])
        self.assertEqual(gaps[0]['delay'], 2)
        self.assertTrue(gaps[1]['same_plot'])
        self.assertNotIn('back', gaps[2])

    def test_specialty_does_not_interrupt_earlier_stages(self):
        links = [f'CSC_MILESTONE_SERVICE_LINK\t19\t1\tQ\t{i}\tS{i}\t110\t111' for i in [2,3,4]]
        links.extend(['CSC_MILESTONE_SERVICE_END\t19\t3\t0','CSC_MILESTONE_SERVICE_END\t20\t0\t0'])
        _, _, gaps = events([site(), *links, lost(**{'class':'specialty'}), back(21),
                             back(23,material='specialty')], {1})
        self.assertEqual(gaps[0]['links_interrupted'], 1)
        self.assertEqual(gaps[0]['delay'], 3)
