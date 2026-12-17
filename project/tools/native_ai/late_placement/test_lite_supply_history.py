"""Small passive-log fixtures for supply follow-up and the two material gates."""
from unittest import TestCase

from lite_supply_history import events, window, service_gaps, industry_outcomes, base_exposure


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
    def test_equipment_at_risk_follows_the_latest_loss_and_actual_stage(self):
        from lite_supply_history import base_bottlenecks
        def q(i,**kw):
            return dict(dict(player=1,plot=i,ready=True,producers=[['3','P','2']],sales=[],
                             materials=[],customer_hosts=[],
                             customers=[['10','3','DISTRICT_X','true','2']]),**kw)
        rows=[q(1),q(2,materials=[['6','BASE','R','false']]),
              q(3,producers=[['2','P2','2']]),q(4),q(5,ready=False),
              q(6,producers=[['4','P4','2']],customers=[['12','4','DISTRICT_Y','true','2']])]
        keys={(1,i,str(i)):dict(turn=10,base=int(i!=3)) for i in range(1,7)}
        keys[1,4,'4']['ended']=99
        lost=[dict(key=(1,1,'1'),turn=t,cause=c,material='base') for t,c in
              [(22,'DISTRICT_HUB'),(74,'harvest'),(102,'DISTRICT_WONDER')]]
        result=base_bottlenecks(rows,{1},keys,lost,100)
        self.assertEqual(sum(r['quarters'] for r in result.values()),5)
        self.assertEqual(result['harvest']['equipped_outside_center'],1)
        self.assertEqual(result['unmatched_owner']['equipped'],1)
        self.assertEqual(result['deposit_needs_work']['equipped'],1)
        self.assertEqual(result['absent_at_start_and_now']['equipped'],0)
        self.assertEqual(result['unexplained']['equipped'],0)

    def test_shared_supplier_has_one_action_and_separate_exchange_clocks(self):
        def interruption(plot,material='base',**clock):
            return dict(key=(1,plot,str(plot+100)),material=material,down=12,
                        lost_plots=[99],links=[{}],**clock)
        first=interruption(10,back=18)
        first['links'].append({})
        second=interruption(20,until=16)
        gaps=[first,second,interruption(10,'specialty'),interruption(30,back=13)]
        removals=[dict(key=g['key'],material='base',decision=True,turn=14,
                       supplier=99,cause='harvest') for g in gaps]
        rows=base_exposure(gaps,removals,20)
        self.assertEqual(len(rows),1)
        self.assertEqual((rows[0]['links'],rows[0]['turns']),(4,17))
        self.assertEqual(rows[0]['actions'],[(14,99,'harvest')])
        self.assertEqual(base_exposure([gaps[-1]],removals,20)[0]['actions'],[])
        early=base_exposure(gaps,removals,12)[0]
        self.assertEqual((early['turns'],early['actions']),(4,[]))

    def test_supply_at_founding_is_fixed_even_if_operation_changes_later(self):
        from lite_investment_results import foundation_mix
        rows=[dict(founded=150,base=2,turns=140),dict(founded=151,base=3,turns=24),
              dict(founded=80,base=1,turns=0),dict(founded=100,base=0,turns=11)]
        mix=foundation_mix(rows)
        self.assertEqual(mix['multiple'],dict(founded=2,operated=2,turns=164,
                         early=1,early_operated=1,early_turns=140))
        self.assertEqual(mix['none']['operated'],1)
        self.assertEqual(mix['single']['early_operated'],0)

    def test_industry_exposure_is_separate_from_later_operation_and_loss(self):
        readings = [f'CSC_MILESTONE_SERVICE_END\t{t}\t0\t0' for t in (150,151)]
        lines = [site(turn=100), site(plot=12,turn=101,quarterType='R',base=0),
                 *readings, 'CSC_MILESTONE_SERVICE_LINK\t150\t1\tQ\t2\tS2\t110\t5',
                 'CSC_MILESTONE_SERVICE_LINK\t151\t1\tR\t2\tS2\t112\t6',
                 lost(turn=151,district=4)]
        report = industry_outcomes(*events(lines,{1}),250)
        self.assertEqual(report['Q'],dict(starts=1,supplied=1,operated=1,supplied_starts_by_100=1,
                                          operated_by_150=1,last_base_decisions=1,already_operated=1,
                                          interruptions=1,resumed=0))
        self.assertEqual((report['R']['supplied'],report['R']['operated_by_150'],
                          report['R']['operated'],report['R']['interruptions']), (0,0,1,0))

    def test_foundation_access_separates_ownership_from_viability(self):
        import tempfile
        from pathlib import Path
        from lite_investment_results import foundation_access
        lines=[]
        for plot,owner,resource,district in [(1,1,'X',-1),(2,-1,'X',-1),(3,3,'X',-1),
                                              (4,1,'Y',-1),(5,1,'X',3),(6,1,'X',-1)]:
            lines.append(site(plot=plot,base=int(plot==6),quarterType='DISTRICT_CSC_Q_QUARTER'))
            lines.append(record('NEIGHBOR',event='foundation',turn=10,plot=plot,owner=owner,
                                resource=resource,district=district))
        lines.extend(['CSC_MILESTONE_SERVICE_LINK\t15 1 Q 2 S 102 101','CSC_MILESTONE_SERVICE_END\t15 1 0'])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            (path/'source.json').write_text('{"original_ai":[1]}')
            (path/'Lua.log').write_text('\n'.join(lines))
            counts=foundation_access(path,{('Q','X'),('OTHER','Y')})
            self.assertEqual(counts['unclaimed'],dict(starts=1,operated=1))
            self.assertEqual([counts[k]['starts'] for k in ('owned_viable','owned_uncounted',
                              'foreign_only','no_base','unknown')],[1,1,1,2,0])

    def test_pooled_rates_weight_exposure_and_use_matched_turns(self):
        from lite_supply_comparison import pooled

        def game(exposed, losses, n, seconds):
            sample = dict(exposed=exposed, lost_to_decisions=losses,
                          decision_rate=losses/exposed if exposed else None)
            runs = dict(turns=42, non_storekeeper=20, by_service={}, chains={'S':2}, economy={},
                        supply_service_gaps=dict(interrupted=1, resumed=1, delays=[5]),
                        turn_seconds=dict(mean=seconds, maximum=seconds+1),
                        cohorts={m:{k:sample for k in ('100','all')} for m in ('base','specialty')})
            return dict(common_popup_free=n, profiles={'control':runs})
        summary = pooled([game(2,1,100,6), game(8,1,150,8)], 'control')
        self.assertEqual(summary['cohorts']['base']['100']['decision_rate'], 0.2)
        self.assertEqual(summary['mean_seconds'], 7.2)
        self.assertEqual(summary['chains'], {'S':4})
        self.assertEqual(summary['supply_service_gaps'], dict(interrupted=2, resumed=2, delays=[5,5]))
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

    def test_return_needs_same_customer_before_another_outage_or_capture(self):
        readings = [f'CSC_MILESTONE_SERVICE_END\t{t}\t0\t0' for t in range(19,31)]
        for turn,customer in [(19,111),(19,112),(19,113),(22,114),(23,111),(26,112),(29,113)]:
            readings.append(f'CSC_MILESTONE_SERVICE_LINK\t{turn}\t1\tQ\t2\tS2\t110\t{customer}')
        for stop in (lost(turn=26), site(turn=26,pid=2,event='ownership-change')):
            f, losses, gaps = events([site(), *readings, lost(district=4), back(22,12), stop], {1})
            self.assertEqual(window(f, losses, 'base', 250)['previously_operating'], 1)
            self.assertEqual(gaps[0]['links_interrupted'], 3)
            self.assertEqual([link['restored'] for link in gaps[0]['links']], [23,None,None])

    def test_stage_four_dual_outage_has_one_clock_for_the_exchange(self):
        readings = [f'CSC_MILESTONE_SERVICE_END\t{t}\t0\t0' for t in range(19,26)]
        for t in (19,25):
            readings.append(f'CSC_MILESTONE_SERVICE_LINK\t{t}\t1\tQ\t4\tS4\t110\t111')
        lines = [site(), *readings, lost(), lost(**{'class':'specialty'}), back(22)]
        self.assertEqual(service_gaps(events(lines,{1})[2]),dict(interrupted=1,resumed=0,delays=[]))
        lines.append(back(24,material='specialty'))
        self.assertEqual(service_gaps(events(lines,{1})[2]),dict(interrupted=1,resumed=1,delays=[5]))

    def test_activation_window_uses_founding_owner_and_first_complete_reading(self):
        readings = [site(base=2), site(11,base=0), site(12,base=1),
                    site(12,turn=110,pid=2,event='ownership-change')]
        for t,d in [(109,110),(110,111),(111,112)]:
            readings.extend([f'CSC_MILESTONE_SERVICE_END\t{t}\t1\t0',
                             f'CSC_MILESTONE_SERVICE_LINK\t{t}\t1\tQ\t2\tS2\t{d}\t101'])
        f, losses, _ = events(readings, {1,2})
        early = window(f,losses,'base',250,100)
        self.assertEqual((early['operated'],early['operated_with_backup']), (1,1))
        all_turns = window(f,losses,'base',250)
        self.assertEqual((all_turns['operated'],all_turns['operated_with_initial_input']), (2,1))
        self.assertEqual(window(f,losses,'specialty',250)['operated'], 0)
