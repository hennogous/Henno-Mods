"""Check the physical gates used to explain a Service shortfall."""
import unittest
from pathlib import Path
from unittest.mock import patch

import rhai5_parity_results as results
from vocabulary_outcomes import (city_center_starts, customer_first_opportunities, next_slot_choices,
                                opening_pair_proximity, service_by_starting_host, service_output_by_acquisition,
                                prepared_customer_choices, supplied_customer_followthrough, workshop_customer_choices)


class CustomerHistoryTest(unittest.TestCase):
    def test_prepared_site_follows_the_last_review_before_the_first_order(self):
        names={('1','7'):{'CITY'}}
        events=[('prepared','1','7',5,'HUB',42),
                ('prepared','1','7',9,'HOLY',51),
                ('prepared','1','7',10,'HUB',43),
                ('order','1','CITY',10,'HUB',43),
                ('none','1','7',10,None,None),
                ('prepared','1','7',11,'HUB',44),
                ('prepared','1','7',15,'HARBOR',60)]
        result=workshop_customer_choices(events,names,[])
        self.assertEqual((result['prepared_city_types'],result['distinct_orders'],
                          result['no_matched_order']),(3,1,1))
        last=result['by_last_review']
        self.assertEqual(last['signed'],dict(cases=1,chose_type=1,chose_target=1))
        self.assertEqual(last['different_host']['cases'],1)
        self.assertEqual(last['different_host']['chose_type'],0)
        names['1','8']={'CITY'}
        self.assertEqual(workshop_customer_choices(events,names,[])['distinct_orders'],0)

    def test_next_order_uses_exact_winner_record_and_last_pre_order_review(self):
        events=[('prepared','1','7',5,'HUB',42),('available','1','7',9,'HUB',40),
                ('order','1','CITY',10,'CAMPUS',41),('none','1','7',10,None,None)]
        receipts={('1','CAMPUS',41,10):dict(priority='kept',type_weight=22,score=45)}
        result=workshop_customer_choices(events,{('1','7'):{'CITY'}},[],receipts)
        row,=result['comparisons']
        self.assertEqual((row['prepared'],row['last_review'],row['target']),(5,9,40))
        self.assertEqual((row['priority'],row['type_weight'],row['score']),('kept',22,45))

    def test_prepared_site_withdrawal_and_single_replacement_are_distinct(self):
        for state in ('single','miss','none'):
            events=[('prepared','1','7',5,'HUB',42),
                    (state,'1','7',6,'HUB' if state!='none' else None,42 if state=='single' else None),
                    ('order','1','CITY',6,'HUB',42)]
            foundation=dict(player='1',city='7',rhai5_winner={'city_name':'CITY'})
            last=workshop_customer_choices(events,{},[foundation])['by_last_review']
            key=state if state!='none' else 'no_cue'
            self.assertEqual(last[key]['chose_target'],int(state=='single'))
            self.assertEqual(last[key]['chose_type'],1)

    def test_prepared_interest_attributes_overlapping_city_windows_once(self):
        windows={(10,'1','1','H'),(11,'1','2','H'),(12,'1','3','H')}
        names={('1','1'):{'A'},('1','2'):{'B'}}
        choices={(12,'1','H'):{'A','B','C'},(13,'1','H'):{'D'},(24,'1','H'):{'A'}}
        result=prepared_customer_choices(windows,names,{(12,'1','H')},choices)
        self.assertEqual(result,dict(prepared_city_types=3,with_native_strategy_query=2,
            local_selections=2,other_city_selections=1,unresolved_city_selections=1))

    def test_first_supplied_census_tracks_host_order_and_ends_on_conquest(self):
        family='BUILDING_CSC_TEST_STAGE_3_SERVICE'
        q=dict(profile='TEST',player=1,plot=17,ready=True,customers=[],
               materials=[('8','BASE','WHEAT','true')])
        paired=dict(q,customers=[('5','3','HOST_UNIQUE','true','0')])
        snapshots=[(150,[q]),(175,[paired]),(225,[q])]
        foundation=dict(turn=140,plot=17,player='1',district_id='8',district='DISTRICT_CSC_TEST_QUARTER',
                        rhai5_winner=dict(city_name='A',turn=139))
        events={('1','8'):{(140,'foundation',17,'TEST')},('3','9'):{(189,'ownership-change',17,'TEST')}}
        links={('1','8'):{(177,family,'1'),(177,family,'2'),(180,family,'1'),(220,family,'1')}}
        orders={('1','HOST_UNIQUE',5,163):dict(city_name='A',turn=163,district='HOST_UNIQUE',plot=5,ordinary=True)}
        result=supplied_customer_followthrough(snapshots,[foundation,foundation],events,links,
                                                {177,220},orders,family,{'HOST','HOST_UNIQUE'},
                                                neighbors={(140,17):{5:{}}})
        self.assertEqual(result,{'without_customer':dict(sites=1,ever_customer=1,ever_supplied_customer=1,
                          ever_service=1,active_producer_turns=1,rhai5_at_or_after_quarter=1,
                          open_choice_observed=1,open_choice_selected_host=1,open_choice_host_on_verified_neighbor=1,
                          open_choice_linked_producer_later_operating=1)})

    def test_next_slot_uses_last_completed_earlier_survey_and_counts_one_decision_per_quarter(self):
        quarter='DISTRICT_CSC_TEST_QUARTER'
        q=dict(profile='TEST',player=1,plot=17,ready=True,customers=[],
               materials=[('8','BASE','WHEAT','true')])
        first=dict(turn=70,district=quarter,city_name='A',ordinary=True)
        foundation=dict(turn=70,plot=17,player='1',city='33',district_id='8',
                        district=quarter,rhai5_winner=first)
        direct={('1',quarter,17,70):first}
        for t,city,kind in [(77,'A','THEATER'),(103,'B','HOST'),(108,'A','CAMPUS'),(120,'A','OTHER')]:
            direct['1',kind,t,t]=dict(turn=t,city_name=city,district=kind,ordinary=True)
        surveys={('1','33'):{100:dict(surveyed=True,admitted=0,published={'HOST'}),
                             107:dict(admitted=2),108:dict(surveyed=True,admitted=3)}}
        counts=supplied_customer_followthrough([(100,[q])],[foundation],{}, {},set(),direct,
                       'BUILDING_CSC_TEST_STAGE_3_SERVICE',{'HOST'},surveys)['without_customer']
        self.assertEqual([counts[key] for key in ('rhai5_no_order','later_slot_after_foundation',
                         'next_slot_CAMPUS','next_slot_survey_reported_admission','next_slot_survey_zero_admitted',
                         'next_slot_survey_published_host_cue','next_slot_empire_previously_founded_host')],[1]*7)
        self.assertNotIn('next_slot_OTHER',counts)

    def test_service_output_follows_owner_and_district_on_observed_turns(self):
        events={('1','7'):{(5,'foundation',43,'Q')},('2','7'):{(20,'ownership-change',43,'Q')},
                ('1','9'):{(21,'ownership-change',43,'Q')}}
        links={('1','7'):{(6,'mill','buyer'),(8,'mill','buyer')},
               ('2','7'):{(19,'mill','buyer'),(20,'mill','buyer'),(20,'mill','second')},
               ('1','9'):{(21,'mill','buyer')}}
        self.assertEqual(service_output_by_acquisition(events,links,{6,19,20,21}),
                         {'foundation':{'mill':1},'unobserved':{'mill':1},'other_founder':{'mill':2},
                          'returned_to_founder':{'mill':1}})

    def test_mature_specialty_chain_requires_simultaneous_supply_and_host(self):
        quarter=dict(player=1,plot=17,population=10,ready=True,sales=[],customers=[],customer_hosts=[],
                     materials=[('8','BASE','WHEAT','true'),('9','SPEC','SALT','true')])
        later=dict(quarter,materials=[],customers=[('10','4','DISTRICT_THEATER','true','0')])
        early=dict(later,population=9,materials=quarter['materials'])
        result=results.mature_stage4_sites([[early],[quarter],[later]],[1])
        self.assertEqual(result,dict(operating=1,owned_both=1,working_both=1,host=1,working_both_with_host=0))

    def test_customer_first_keeps_same_turn_order_and_ignores_rival_quarters(self):
        quarter='DISTRICT_CSC_TEST_QUARTER'
        plots=[dict(index=i,neighbors=ring,water=False,impassable=False) for i,ring in
               enumerate([[1],[0,2],[1,3],[2,4],[3]])]
        plots[2]['resource']='R'
        opening=dict(plots=plots,features=[],material_tags=[dict(tag='CLASS_CSC_TEST_BASE',type='R')])
        history={('2','HOST',0,10):{},('3',quarter,1,10):{},('2','HOST',4,15):{},
                 ('2',quarter,3,15):{}}
        result=customer_first_opportunities(opening,history,{2},'BUILDING_CSC_TEST_SERVICE',['HOST'])
        self.assertEqual(result,dict(customer_foundations=2,customer_first=2,
            with_opening_base_layout=2,later_quarter_on_layout=1))
        blocked={('2','OTHER',2,1):{},**history}
        result=customer_first_opportunities(opening,blocked,{2},'BUILDING_CSC_TEST_SERVICE',['HOST'])
        self.assertFalse(result.get('with_opening_base_layout'))

    def test_customer_first_requires_a_new_offer_before_the_site_is_taken(self):
        quarter='DISTRICT_CSC_TEST_QUARTER'
        opening=dict(plots=[dict(index=i,neighbors=ring,water=False,impassable=False,
            resource='R' if i==2 else None) for i,ring in enumerate([[1,3],[0,2],[1,3],[0,2]])],
            features=[],material_tags=[dict(tag='CLASS_CSC_TEST_BASE',type='R')])
        def cue(turn,plot=1,owner='2',gain=6):
            return dict(player=owner,district=quarter,plot=plot,turn=turn,gain=gain)
        def count(events,rows):
            return customer_first_opportunities(opening,{('2','HOST',0,10):{},**events},
                {2},'BUILDING_CSC_TEST_SERVICE',['HOST'],rows)
        foundation={('2',quarter,1,20):{}}
        ignored=[cue(9),cue(10),cue(20),cue(21),cue(12,owner='3'),cue(12,gain=0)]
        self.assertNotIn('later_positive_target',count(foundation,ignored))
        offers=[cue(11),cue(12),cue(13,plot=3)]
        converted=count(foundation,offers)
        self.assertEqual(converted['later_positive_target'],1)
        self.assertEqual(converted['target_later_founded'],1)
        rival={('3',quarter,1,15):{}}
        self.assertEqual(count(rival,offers)['target_left_unclaimed'],1)
        self.assertEqual(count(rival,[cue(11)])['all_targets_taken_elsewhere'],1)

    def test_next_slot_follows_one_city_and_uses_the_second_quarters_own_service_turns(self):
        a,b='DISTRICT_CSC_A_QUARTER','DISTRICT_CSC_B_QUARTER'
        direct={}
        def place(player,city,turn,kind,plot,ordinary=True):
            choice=dict(city_name=city,turn=turn,district=kind,plot=plot,ordinary=ordinary)
            direct[str(player),kind,plot,turn]=choice
            return choice
        place(1,'A',8,'HUB',1)
        place(1,'A',9,a,2)
        place(1,'A',9,'SAME_TURN',3)
        place(1,'B',10,'OTHER_CITY',9)
        place(2,'A',10,'OTHER_PLAYER',10)
        place(1,'A',11,'AQUEDUCT',4,False)
        second=place(1,'A',20,b,5)
        physical=[dict(player='1',plot=5,district=b,turn=21,rhai5_winner=second,
                       base=1,spec=0,recorded_service_link_turns=32)]
        ring={i:dict(owner='1' if i==0 else '2',district=str(i)) for i in range(6)}
        offers=[dict(player='1',gain=2,rhai5_choices=[dict(second,outcome='quarter_on_target')])]
        row,=next_slot_choices(direct,physical,{(21,5):ring},{'TEMPLE_HOST':'0','OTHER':'1'},offers,{1})
        self.assertEqual((row['first'],row['next'],row['turn'],row['service_turns']),(a,b,20,32))
        self.assertEqual(row['prior_types'],['HUB'])
        self.assertEqual(row['adjacent_districts'],['TEMPLE_HOST'])
        self.assertTrue(row['positive_offer'] and row['complete_ring'])

    def test_existing_customer_uses_foundation_owner_and_resolved_service_links(self):
        service='BUILDING_CSC_TEST_STAGE_3_SERVICE'
        event=dict(district='DISTRICT_CSC_TEST_QUARTER',player='1',plot=5,turn=20,district_id='7',base=1)
        sites=[event,event,dict(event,plot=6,district_id='8'),dict(event,plot=7,district_id='9')]
        ring={i:dict(owner='2',district='4') for i in range(6)}
        rings={(20,5):{0:dict(owner='1',district='8')},(20,6):ring}
        links={('1','7'):{(19,service,'2'),(21,service,'2'),(21,service,'3'),(22,service,'2')}}
        report=service_by_starting_host(sites,rings,{'HOST':'4','UNIQUE':'8'},links,{19,21},
                                       service,['HOST','UNIQUE'])
        self.assertEqual(report['host_present'],dict(founded=1,with_base=1,ever_operated=1,service_turns=2))
        self.assertEqual(report['host_absent']['ever_operated'],0)
        self.assertEqual(report['ring_incomplete']['founded'],1)

    def test_opening_pair_requires_two_deposits_and_tracks_distance(self):
        quarter = 'DISTRICT_CSC_TEST_QUARTER'
        # Index 1 borders a single resource belonging to both classes.
        # Index 2 also borders a distinct Base, making it the only pair site.
        rings = [[1], [0, 2, 3], [1, 3, 4], [1, 2], [2]]
        plots = [dict(index=i, neighbors=ring, water=False, impassable=False)
                 for i, ring in enumerate(rings)]
        plots[3]['resource'] = 'dual'
        plots[4]['resource'] = 'base'
        tags = [dict(tag='CLASS_CSC_TEST_'+kind, type=resource) for kind, resource in
                [('BASE', 'base'), ('BASE', 'dual'), ('SPEC', 'dual')]]
        opening = dict(plots=plots, material_tags=tags, features=[])
        events = [dict(district=quarter, plot=i) for i in [0, 1, 2]]
        self.assertEqual(opening_pair_proximity(opening, events)[quarter],
                         dict(opening_sites=1, founded=3, exact=1, within_one=2, within_two=3))

    def test_queue_fallback_is_separate_from_contracts_and_purchases(self):
        def pick(turn,city='A',player='1',item='UNIT_BUILDER',source='Generic Offense'):
            return [str(turn),player,city,'','',item,source]
        rows=[pick(200),pick(201),pick(202,'FAITH PURCHASE'),pick(202,'PURCHASE'),
              pick(202,player='0'),pick(202,item='SUBMITTED'),pick(203,'B'),
              pick(204),pick(205),pick(206,source='Build City Improvement'),
              pick(207),pick(208,item='UNIT_TANK'),pick(209),pick(250),pick(251)]
        windows=results.production_windows(rows,{1})
        self.assertEqual(windows[200]['orders'],1)
        self.assertEqual(dict(windows[250]),dict(orders=9,builders=8,generic_units=8,
                         generic_builders=7,third_or_later_in_a_row=1))

    def test_founding_ring_uses_own_center_and_same_turn(self):
        sites=[dict(player='1',district='Bakers',base=1,turn=t,plot=19) for t in [40,70,99]]
        neighbor=dict(district='7',owner='1')
        rings={(40,19):{i:neighbor for i in range(6)},
               (70,19):{i:dict(neighbor,owner='2') for i in range(6)},
               (99,19):{1:neighbor}}
        self.assertEqual(city_center_starts(sites,rings,'7')['Bakers'],
                         dict(founded=3,observed=2,beside_center=1,beside_center_with_owned_base=1))
        self.assertEqual(city_center_starts(sites,rings,None)['Bakers'],dict(founded=3))

    def test_service_damage_follows_the_same_plot_through_conquest(self):
        lines=[
            'CSC_QUARTER_WATCH_SITE\tplayer=3\tdistrictID=41\tplot=983',
            'CSC_MILESTONE_SERVICE_LINK\t200 3 BAKERS 3 INNKEEPER 41 5',
            'CSC_MILESTONE_SERVICE_LINK\t200 3 BAKERS 3 INNKEEPER 41 5',
            'CSC_QUARTER_WATCH_SITE\tplayer=2\tdistrictID=7\tplot=983',
            'CSC_MILESTONE_SERVICE_LINK\t211 2 BAKERS 3 INNKEEPER 7 6',
            'CSC_MILESTONE_SERVICE_LINK\t212 0 BAKERS 3 INNKEEPER 4 6',
        ]
        summary=results.service_sites_at_endpoint(lines,{2,3},[dict(plot=983,complete=True,ready=False)])
        self.assertEqual(summary.pop('lifetimes')['INNKEEPER'],
                         dict(links=2,first_turn_sum=411,active_turns=2,interrupted_turns=0,
                              absent_after_last=89,active_at_end=0))
        cohorts=summary.pop('cohorts')
        self.assertEqual(cohorts[200],dict(opening=1,closing=0,retained_turns=1,missed_turns=49,
                                           revived_turns=0,new_turns=0,unmapped_link_turns=0))
        self.assertEqual(summary,dict(through_200=1,last_50=1,last_active=211,owner_district_keys=2,
                                      unresolved_keys=0,plots=[983],missing=[],damaged=[983]))

    def test_interruption_requires_the_same_buyer_to_return(self):
        links=[(5,2,4,'I',2),(5,2,4,'I',2),(7,2,4,'I',2),
               (6,2,4,'I',3),(9,2,4,'I',3),(8,2,4,'S',2)]
        report=results.link_lifetimes(links,8)
        self.assertEqual(report['I'],dict(links=2,first_turn_sum=11,active_turns=3,
                         interrupted_turns=1,absent_after_last=3,active_at_end=0))
        self.assertEqual(report['S']['active_at_end'],1)
        self.assertEqual(results.link_lifetimes([],8),{})

    def test_observer_gaps_are_excluded_from_both_loss_measures(self):
        links=[(200,2,4,'S',1),(207,2,4,'S',1),(250,2,4,'S',1)]
        sample={200,205,207,249}
        c=results.link_lifetimes(links,250,sample)['S']
        self.assertEqual((c['active_turns'],c['interrupted_turns'],c['absent_after_last']),(2,1,1))
        self.assertIsNone(c['active_at_end'])
        cohort=results.service_cohort(links,{(2,4):{22}},200,250,sample)
        self.assertEqual(cohort['missed_turns'],2)
        self.assertIsNone(cohort['closing'])
        self.assertIsNone(results.service_cohort(links,{},150,200,sample))

    def test_cohorts_distinguish_revived_and_new_services_on_one_quarter(self):
        sites={(2,4):{22}, (2,6):{88,89}}
        links=[(199,2,4,'S',1),(201,2,4,'S',2),(201,2,4,'S',3),
               (203,2,4,'I',2),(250,2,4,'I',2),(210,2,6,'S',1)]
        self.assertEqual(results.service_cohort(links,sites,200,250),
                         dict(opening=0,closing=1,retained_turns=0,missed_turns=0,
                              revived_turns=1,new_turns=2,unmapped_link_turns=1))

    def test_late_production_tracks_owner_and_city_and_excludes_observer(self):
        before=[('CITY','1\t5\t4\t20.25\t3'),('CITY','2\t8\t6\t32\t2'),
                ('CITY','0\t5\t3\t80\t1')]
        after=[('CITY','1\t5\t3\t11.5\t1'),('CITY','1\t8\t6\t5.5\t0')]
        self.assertEqual(results.production_change(before,after,{1,2}),
                         dict(retained=1,exits=1,entries=1,retained_before=20.25,
                              retained_after=11.5,exit_production=32,entry_production=5.5))

    def test_workshop_reservations_do_not_count_as_completed_purchases(self):
        lines=[
            'RH_m023: ~0qo~156 P5 K192 BUILDING_GRANARY in Stirling (housing 17 for population 19',
            'RH_m023: ~0qo~157 P5 K195 BUILDING_GRANARY~0w7~65536 (gate G4 took the vault)',
            'RH_m023: ~0qo~165 P5 K193 BUILDING_GRANARY in Dundee for 130g (worldbuilder',
            'RH_m023: ~0qo~166 P5 K196 BUILDING_GRANARY in Other City',
            'RH_m023: ~0qo~168 P0 K193 BUILDING_GRANARY in Observer for 130g',
            'RH_m023: ~0qo~176 P5 K193 BUILDING_GRANARY in Other City for 130g',
        ]
        report=results.workshop_building_orders(lines,{5},150,175)
        self.assertEqual(report['by_building']['BUILDING_GRANARY'],dict(reserved=1,released=1,bought=1,failed=1))
        self.assertEqual(report['events'][2],dict(turn=165,player=5,action='bought',
                         building='BUILDING_GRANARY',city='Dundee',gold=130))

    def test_a_buyer_and_a_later_producer_must_overlap(self):
        def sample(turn, first, third, buyer, working=True):
            row = dict(player=1, city=5, plot=55, profile='TAILORS', ready=True, sales=[],
                       materials=[('56','BASE','COTTON',str(working).lower())],
                       customer_hosts=[('54','HOLY_SITE','true','false')],
                       customers=[('54','3','HOLY_SITE','true',buyer)],
                       producers=[('2','WORKSHOP',first),('3','TAILOR',third)])
            return (f'full-census-{turn}.json',[row])

        samples = dict([sample(100,'0','0','2'), sample(125,'2','2','1'),
                        sample(150,'2','2','2',False), sample(175,'2','0','2'),
                        sample(200,'2','2','2')])
        with patch.object(results,'load',return_value={'original_ai':[1]}), \
                patch.object(results,'quarter_rows',side_effect=lambda path:samples[path.name]):
            def counts(end):
                row, = results.customer_history(Path('.'),range(100,end+1,25))
                return tuple(row[key] for key in ('supplied_pair','working_customer','first_producer',
                                                   'stage_producer','buyer_and_first_producer','both_buildings'))
            self.assertEqual(counts(150),(1,1,1,1,0,0))
            self.assertEqual(counts(175),(1,1,1,1,1,0))
            self.assertEqual(counts(200),(1,1,1,1,1,1))
