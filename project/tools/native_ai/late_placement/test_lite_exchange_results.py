"""Verify attribution across the two physical district identities in a plan."""
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from lite_exchange_results import analyse, read


def receipt(kind, *fields):
    return 'Test: CSC_' + kind + '\t' + '\t'.join(map(str, fields))


def district(t, plot, kind, event='foundation', player=2, city=11):
    tag = 'SITE' if kind == 4 else 'OTHER_DISTRICT'
    return receipt('QUARTER_WATCH_'+tag, 'turn='+str(t), 'player='+str(player), 'city='+str(city),
                   'plot='+str(plot), 'district='+str(kind), 'districtID='+str(plot+100),
                   'event='+event, 'complete=false')


def plan(t, step, since=10, target=44):
    return receipt('LITE_EXCHANGE', t, 2, 11, since, 11, 4, 33, 8, target, 56, 70, step)


def operate(t, unresolved=0):
    return [receipt('MILESTONE_SERVICE_LINK',t,2,'TAILORS',3,'SACRISTAN',133,144),
            receipt('MILESTONE_SERVICE_END',t,1,unresolved)]


def evaluate(*events):
    indices = [receipt('QUARTER_WATCH_DISTRICT_INDEX','index='+str(ix),'districtType='+kind)
               for ix,kind in [(4,'DISTRICT_CSC_TAILORS_QUARTER'),(8,'HOLY_SITE'),(9,'HUB')]]
    return analyse(indices + list(events), {33:{44,45},44:{33,34}})


class ExchangeResults(unittest.TestCase):
    def test_follow_the_planned_host_even_after_changing_city_or_losing_the_source(self):
        from lite_pair_followthrough import follow
        prefix = [receipt('QUARTER_WATCH_DISTRICT_INDEX','index=4','districtType=TAILORS'),
                  receipt('QUARTER_WATCH_DISTRICT_INDEX','index=8','districtType=HOLY_SITE'),
                  receipt('VOCAB_SITE',10,2,11,'LOC_CITY', 'TAILORS',33,1),plan(10,'layout'),
                  district(12,33,4),receipt('LITE_SITE_PRICE',13,2,11,'HOLY_SITE',44,1,18,'true'),
                  receipt('LITE_CUSTOMER_INVESTMENT',13,2,11,'HOLY_SITE',
                                            44,'available','working_supply'),
                  receipt('LITE_FUTURE_BUYER',13,2,11,44,'TEMPLE'),plan(13,'customer')]
        geo={33:{44,45}}

        def result(*more,orders=None):
            logs=prefix+list(more)
            cases=analyse(logs,geo)['spells']
            return next(follow(logs,cases,geo,orders or ({},{},{}),
                               {(2,'HOLY_SITE'):[(13,'Following'),(14,'Stopped')]}))

        row=result(district(14,44,8,city=12),*operate(15),*operate(16,unresolved=1),
                   district(17,33,4,event='ownership-change',player=1),*operate(18))
        self.assertEqual((row['result'],row['planned_sales']),('adjacent',1))
        self.assertTrue(row['forecast'] and row['ready_offer'])
        self.assertTrue(row['confident_ready'] and row['same_source'] and row['strategy_covered'])
        self.assertEqual(result()['result'],'no_new_local_request')
        orders=({(2,'LOC_CITY'):[(13,'HOLY_SITE','1','Build City District')]},
                {(2,'LOC_CITY','HOLY_SITE','b'):{13}},{(2,'LOC_CITY','HOLY_SITE',16):{'b'}})
        self.assertEqual(result(orders=orders)['result'],'unbuilt_request')
        other=result(district(16,99,8),orders=orders)
        self.assertEqual((other['result'],other['request'],other['site_reviews']),('elsewhere',13,0))

    def test_cooperation_links_only_the_same_player_and_pass_without_double_counting(self):
        from lite_cooperation_results import opportunities
        hint = receipt('EXCHANGE_ADJUSTMENT',137,1,77,'DISTRICT_HOLY_SITE',1536,1610,1536,3,6,6)
        choices = opportunities([
            receipt('WORKSHOP_CUSTOMER_PASS',137,1,77), hint, hint,
            'RH_m028: K243 T137 P1 CITY DISTRICT_DAM~00c~55,20~',
            'RH_m028: K243 T137 P1 CITY DISTRICT_HOLY_SITE~00c~56,20~1b9~2 | ~1i6~54.3~',
            receipt('WORKSHOP_CUSTOMER_PASS',137,1,78),
            'RH_m028: K243 T137 P1 ELSEWHERE DISTRICT_CAMPUS~00c~55,22~'], 74)
        result, = choices.values()
        self.assertTrue(result['chosen'])
        self.assertEqual([x['final'] for x in result['choices']], [None,54.3])

    def test_napata_replay_uses_the_customer_city_for_both_sites(self):
        from lite_working_input import napata_hub
        site = 'RH_m028: CSC_WORKSHOP_CUSTOMER_SITE\t113\tDISTRICT_COMMERCIAL_HUB\t1856\t34.2\t3\t3\t1\t1\t131073'
        self.assertTrue(napata_hub(site))
        self.assertFalse(napata_hub(site.replace('131073','327684')))
        self.assertTrue(napata_hub('RH_m028: CSC_WORKSHOP_SITE_CONTEXT\t113\t1\t131073\tDISTRICT_COMMERCIAL_HUB\t1861\t1'))
        self.assertTrue(napata_hub('RH_m028: K243 T113 P1 LOC_CITY_NAME_NAPATA DISTRICT_COMMERCIAL_HUB~00c~11,25~'))

    def test_loss_uses_current_supplier_and_the_planning_city_review(self):
        def loss(plot):
            return receipt('QUARTER_WATCH_SUPPLIER_LOSS','player=2','class=base',
                           'lastDeposit=true','turn=12','quarter=33','supplier='+str(plot))
        events = [plan(10,'customer'),loss(50),receipt('LOCAL_CUE_REVIEW',13,2,11)]
        self.assertEqual(evaluate(*events)['last_base_review'], dict(delays=[],pending=0))
        events = [plan(10,'customer'),loss(56),receipt('LOCAL_CUE_REVIEW',13,2,20)]
        self.assertEqual(evaluate(*events)['last_base_review'], dict(delays=[],pending=1))
        events.extend([receipt('LITE_EXCHANGE_END',15,2,11),receipt('LOCAL_CUE_REVIEW',15,2,11)])
        self.assertEqual(evaluate(*events)['last_base_review'], dict(delays=[3],pending=0))

    def slots(self, *between, target=44):
        names = {4:'DISTRICT_CSC_TAILORS_QUARTER', 8:'DISTRICT_HOLY_SITE'}
        events = [
            plan(10, 'layout'),
            'RH_m028: K243 T11 P2 CITY DISTRICT_CSC_TAILORS_QUARTER~00c~3,3~1ig~1/1',
            district(12, 33, 4),
            *between,
            'RH_m028: K243 T19 P2 CITY DISTRICT_AQUEDUCT~00c~2,3~1gt~1.7',
            district(19, 32, 8),
            f'RH_m028: K243 T20 P2 CITY DISTRICT_HOLY_SITE~00c~{target%10},{target//10}~1gf~2/2',
            receipt('LOCAL_CUE_REVIEW',20,2,11),
            district(20, target, 8)]
        return analyse(events,{33:{44}},names,width=10)['workshop_slots']

    def test_next_slot_uses_last_review_before_workshop_not_before_observer(self):
        result = self.slots(receipt('LIGHT_CUSTOMER',17,2,11,'DISTRICT_HOLY_SITE',45),
                            receipt('LITE_SERVICE_SITE_PATTERN',17,2,11,'DISTRICT_HOLY_SITE',44),
                            receipt('LOCAL_CUE_REVIEW',17,2,11))
        self.assertEqual(result['counts'], dict(planned_quarters=1, filled_capacity=1,
                         next_foundation=1, customer_cue=1, cue_beside_anchor=1, cued_site_chosen=1))
        self.assertEqual(result['winners'], {'DISTRICT_HOLY_SITE':1})

    def test_empty_review_and_type_interest_do_not_count_as_site_clues(self):
        result = self.slots(receipt('LIGHT_CUSTOMER',15,2,11,'DISTRICT_HOLY_SITE',44),
                            receipt('LOCAL_CUE_REVIEW',15,2,11),
                            receipt('LITE_STANDING_CUSTOMER',17,2,11,'DISTRICT_HOLY_SITE',44),
                            receipt('LOCAL_CUE_REVIEW',17,2,11))
        self.assertEqual(result['counts']['no_customer_cue'], 1)

    def test_next_slot_excludes_replaced_anchor(self):
        result = self.slots(target=33)
        self.assertEqual(result['counts']['anchor_replaced'], 1)
        self.assertFalse(result['winners'])

    def test_choice_takes_first_slot_per_review_and_separates_military_placements(self):
        names = {4:'DISTRICT_CSC_TAILORS_QUARTER',8:'DISTRICT_HOLY_SITE',9:'DISTRICT_AERODROME'}
        def place(t, kind, plot, branch='ig'):
            return [f'RH_m028: K243 T{t} P2 CITY {names[kind]}~00c~{plot%10},{plot//10}~1{branch}~1/2',
                    district(t,plot,kind)]
        events = [plan(10,'layout'),receipt('LITE_CUSTOMER_INVESTMENT',10,2,11,names[8],44),
                  receipt('LOCAL_CUE_REVIEW',10,2,11),*place(11,4,33),*place(11,8,44),
                  plan(12,'customer'),receipt('LOCAL_CUE_REVIEW',12,2,11),*place(14,9,47,'gk'),
                  plan(15,'customer'),receipt('LOCAL_CUE_REVIEW',15,2,11),*place(16,8,45)]
        out=analyse(events,{33:{44,45}},names,width=10)['workshop_slots']['choices']
        self.assertEqual(out['layout'],dict(ordinary=1,customer_cue=1,quarter_win=1,quarter_with_customer_cue=1))
        self.assertEqual(out['customer'],dict(ordinary=1,military_branch=1,no_matching_cue=1,
                                              customer_elsewhere=1,alternate_adjacent=1))

    def test_next_slot_counts_renewal_without_a_new_pattern(self):
        result = self.slots(receipt('LITE_SERVICE_SITE_PATTERN',14,2,11,'DISTRICT_HOLY_SITE',44),
                            receipt('LOCAL_CUE_REVIEW',14,2,11),
                            receipt('LITE_CUSTOMER_INVESTMENT',17,2,11,'DISTRICT_HOLY_SITE',44),
                            plan(17,'customer'),receipt('LOCAL_CUE_REVIEW',17,2,11))
        self.assertEqual(result['counts']['cued_site_chosen'], 1)
        silent = self.slots(plan(17,'customer'),receipt('LOCAL_CUE_REVIEW',17,2,11))
        self.assertEqual(silent['counts']['uncued_customer_plan'], 1)
        self.assertEqual(silent['withheld'], {'unrecorded': 1})

    def test_only_final_quiet_review_reports_why_a_customer_cue_was_withheld(self):
        def held(t, reason):
            return receipt('LITE_CUSTOMER_WITHHELD',t,2,11,8,44,reason,45)
        earlier = (held(15,'awaiting_admission'), plan(15,'customer'),receipt('LOCAL_CUE_REVIEW',15,2,11))
        latest = (held(17,'stronger_site'),plan(17,'customer'),receipt('LOCAL_CUE_REVIEW',17,2,11))
        self.assertEqual(self.slots(*earlier,*latest)['withheld'], {'stronger_site': 1})
        miss = receipt('LITE_CUSTOMER_SEARCH_MISS',17,2,11,'DISTRICT_HOLY_SITE',43,2)
        self.assertFalse(self.slots(*earlier,miss,*latest)['withheld'])

    def test_competing_cue_expires_on_new_review_withdrawal_or_first_foundation(self):
        rival = receipt('VOCAB_SITE',10,2,11,'Town','HUB',34,12)
        withdraw = receipt('LITE_EXCHANGE_WITHHELD',10,2,11,'HUB',34)
        review = receipt('LOCAL_CUE_REVIEW',11,2,11)
        actual = district(12,34,9)
        wanted = district(13,33,4)
        def result(*events):
            return evaluate(*events)['competing_quarter_cues'].get('quarter',{})
        self.assertEqual(result(rival,plan(10,'quarter'),actual,wanted),dict(reviews=1,other_quarter_exact=1))
        self.assertEqual(result(rival,plan(10,'quarter'),wanted,actual),dict(reviews=1,plan_exact=1))
        self.assertEqual(result(rival,plan(10,'quarter'),review,actual),dict(reviews=1))
        self.assertEqual(result(rival,withdraw,plan(10,'quarter'),actual),{})

    def test_follow_the_same_saved_pair_through_either_placement_order(self):
        quarter, customer = district(11,33,4), district(11,44,8)
        cue = receipt('LITE_SERVICE_SITE_PATTERN',12,2,11,'HOLY_SITE',44)
        data = evaluate(plan(10,'layout'),quarter,cue,plan(12,'customer'),
                        district(13,44,8),*operate(15))
        self.assertEqual(data['layout_handoffs']['quarter'], dict(
            first_foundations=1,same_plan=1,second_cue=1,both_founded=1,later_service=1))
        other = evaluate(plan(10,'layout'),customer,plan(12,'quarter'),district(13,33,4))
        self.assertEqual(other['layout_handoffs']['customer']['both_founded'],1)
        revised = evaluate(plan(10,'layout'),quarter,plan(12,'customer',since=12),
                           district(13,44,8),*operate(15))
        self.assertEqual(revised['layout_handoffs']['quarter'],dict(first_foundations=1))
        self.assertEqual(revised['physical_handoffs']['quarter']['service_turns'],1)
        self.assertEqual(other['physical_handoffs']['customer']['original_plot'],1)

    def test_follow_adjacent_alternative_until_anchor_captured(self):
        alt=district(14,45,8,city=12)
        finish=district(16,45,8,event='completion',city=12).replace('complete=false','complete=true')
        link=receipt('MILESTONE_SERVICE_LINK',17,2,'TAILORS',3,'SACRISTAN',133,145)
        done=receipt('MILESTONE_SERVICE_END',17,1,0)
        rows=[plan(10,'layout'),district(11,33,4),receipt('LITE_EXCHANGE_END',12,2,11)]
        data=evaluate(*rows,alt,finish,link,link,done)
        self.assertEqual(data['physical_handoffs']['quarter'],dict(
            starts=1,second_founded=1,alternate_only=1,second_completed=1,operated=1,service_turns=1))
        lost=evaluate(*rows,district(13,33,4,event='ownership-change',player=3),alt,finish,link,done)
        self.assertEqual(lost['physical_handoffs']['quarter'],dict(starts=1))

    def test_shortlist_needs_a_surviving_cue_until_the_foundation(self):
        rank=receipt('LITE_OPENING_RANK',10,2,11,4,34,33,8,44,2,9)
        limit=receipt('LITE_OPENING_LIMIT',10,2,11,5,9)
        kind='DISTRICT_CSC_TAILORS_QUARTER'
        cue=receipt('VOCAB_SITE',10,2,11,'Town',kind,33,12)
        hold=receipt('LITE_EXCHANGE_WITHHELD',10,2,11,kind,33)
        review=receipt('LOCAL_CUE_REVIEW',10,2,11)
        placed=district(11,33,4)
        data=evaluate(rank,limit,cue,review,placed,placed)['opening_shortlist']
        self.assertEqual((data['comparisons'],data['changed_leader_cued'],data['founded_on_revised_cue']),(1,1,1))
        self.assertEqual((data['discarded'],data['max_extra_per_city_turn']),(1,24))
        self.assertNotIn('changed_leader_cued',evaluate(rank,cue,hold,review,placed)['opening_shortlist'])
        later=receipt('LOCAL_CUE_REVIEW',11,2,11)
        self.assertNotIn('founded_on_revised_cue',evaluate(rank,cue,review,later,placed)['opening_shortlist'])

    def test_delivery_comparison_follows_contract_purchases_and_return_turn(self):
        import json
        from rhai5_saved_building_replay import compare
        with TemporaryDirectory() as temp:
            root=Path(temp)
            (root/'source.json').write_text('{"original_ai":[2]}')
            pair=root/'replay'
            variants=('delivery-a','delivery-b')
            for name in variants:
                arm=pair/name
                arm.mkdir(parents=True)
                files={'CSC_AI_Lite.lua':name,'CSC_Q_ALL_AI_Lite.sql':name,
                       'ModSupport_RHAI5_Lite.sql':'same','Civ Supply Chains.modinfo':'same'}
                inputs=dict(save='x',start=10,end=11,paired_building_observer='preview',
                            workshop_customer_observer='choice',first_building='afterCompletion',delivery=files)
                (arm/'inputs.json').write_text(json.dumps(inputs))
                (arm/'result.json').write_text(json.dumps(dict(inputs=inputs)))
                for file in ('session-closed.json','preferences-restored.json'):
                    (arm/file).write_text('{"verified":true}')
                (arm/'AI_CityBuild.csv').write_text(
                    '10, 2, Town, , CONTRACT 23, SUBMITTED, NO_UNIT, BUILDING_TEST, NO_DISTRICT, VALUE 100\n'
                    '10, 2, PURCHASE, , , BUILDING_TEST, City Building, CONTRACT 23\n'
                    '10, 2, PURCHASE, , , BUILDING_TEST, City Building, CONTRACT 25\n')
                (arm/'City_BuildQueue.csv').write_text('10, Town, 8, UNIT_OTHER\n')
                (arm/'Lua.log').write_text(
                    'PlotInfo: CSC_BUILDING_COMPETITION_SAMPLE\t10\n'
                    'PlotInfo: CSC_BUILDING_COMPETITION\t10\t2\t11\tTown\tBUILDING_TEST\t-\tBUILDING_TEST\ttrue\t48\tfalse\n'
                    'PlotInfo: CSC_MILESTONE_SERVICE_END\t10\t0\t0\n'
                    'PlotInfo: CSC_MILESTONE_SERVICE_LINK\t11\t2\tQ\t3\tSERVICE\t133\t144\n'
                    'PlotInfo: CSC_MILESTONE_SERVICE_END\t11\t1\t0\n')
            result=compare(pair,variants,delivery=True)
            self.assertEqual(result['common_service_turns'],[11])
            self.assertEqual(result['service_turns'][variants[0]],{'SERVICE':1})
            for row in result['building_comparisons']:
                self.assertEqual(row['purchases'],[{'turn':10,'contract':'CONTRACT 23'}])
                self.assertEqual(row['live_forecasts'],{10:48.0})
            inputs['paired_building_observer']='different'
            (arm/'inputs.json').write_text(json.dumps(inputs))
            (arm/'result.json').write_text(json.dumps(dict(inputs=inputs)))
            with self.assertRaisesRegex(RuntimeError,'observers'):
                compare(pair,variants,delivery=True)

    def test_reload_plan_precedes_observer_index(self):
        events=[plan(10,'customer'),receipt('QUARTER_WATCH_DISTRICT_INDEX','index=4','districtType=Q'),
                receipt('QUARTER_WATCH_DISTRICT_INDEX','index=8','districtType=H'),district(11,44,8)]
        with TemporaryDirectory() as folder:
            path=Path(folder)
            (path/'Lua.log').write_text('\n'.join(events))
            result=read(path)
        self.assertEqual(result['by_step']['customer']['exact_customer'],1)

    def test_spells_and_service_turns_use_distinct_identities(self):
        result = evaluate(plan(10,'layout'), district(11,33,4),
                          receipt('LIGHT_CUSTOMER',12,2,11,'HOLY_SITE',44,'X',1),
                          plan(12,'customer'),plan(14,'customer'),district(14,44,8),
                          receipt('LITE_EXCHANGE_END',15,2,11,33,44),
                          *operate(23),*operate(23),*operate(24,1),*operate(25),
                          district(26,44,8,'ownership-change',player=3),*operate(27))
        self.assertEqual(result['by_step']['layout']['exact_quarter'],1)
        customer = result['by_step']['customer']
        self.assertEqual((customer['spells'],customer['spans_reviews'],customer['with_customer_cue']),(1,1,1))
        self.assertEqual((customer['exact_customer'],result['exact_service_links']),(1,1))
        self.assertEqual(result['exact_service_turns'],{'SACRISTAN':2})

    def test_alternate_adjacent_site_and_first_competing_slot(self):
        result = evaluate(district(8,33,4,'loaded'),plan(10,'customer'),district(11,80,9),
                          district(15,45,8,city=12))
        self.assertEqual(result['spells'][0]['next_city_district'],'HUB')
        self.assertEqual(result['by_step']['customer']['alternate_adjacent'],1)
        self.assertFalse(result['exact_service_turns'])

    def test_unrelated_foundation_occupies_target_before_host(self):
        result = evaluate(plan(10,'customer'),district(10,44,9),district(11,66,8))
        self.assertEqual(result['lost_to']['customer'],{'HUB':1})
        self.assertEqual(result['spells'][0]['delay'],0)

    def test_reassignment_and_customer_first(self):
        result = evaluate(district(10,44,8),plan(10,'quarter'),plan(12,'quarter',12,45),
                          district(13,33,4,'first-observed'),district(14,33,4,'completion'))
        self.assertEqual([r['outcome'] for r in result['spells']],['revised','open'])

    def test_low_resolution_timer_is_flagged(self):
        result = evaluate(receipt('LOCAL_CUE_LUA_MICROS',1,1000000),receipt('LOCAL_CUE_LUA_MICROS',2,0))
        self.assertIsNone(result['sampled_guidance_ms']['maximum'])
        self.assertEqual(result['sampled_guidance_ms']['increment'],1000)
