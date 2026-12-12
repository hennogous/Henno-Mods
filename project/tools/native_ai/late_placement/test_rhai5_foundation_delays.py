"""Check attribution and exposure windows for the Workshop foundation audit."""
import json
from pathlib import Path
import tempfile
import unittest

from rhai5_foundation_delays import opening_orders, opening_summary, placements, removal_history, report, review_delays, review_summary
from full_game_results import native_rows, segments


def start(turn, player=3):
    return f'RH_m028: K243 T{turn} P{player} NEW CITY DISTRICT_CSC_TEST~00c~5,8~1ig~1/2'


def finish(turn, original):
    return f'RH_m028: K215 T{turn} P3 DISTRICT_CSC_TEST~00c~5,8~1fu~{original}~1ky~{turn-original}'


class FoundationDelays(unittest.TestCase):
    def test_final_stint_excludes_paused_work_and_post_completion_reviews(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'source.json').write_text('{"original_ai":[3],"map_signature":[74,46,0]}')
            (root/'protocol.json').write_text('{"turn":100}')
            (root/'City_BuildQueue.csv').write_text('')
            event=('CSC_QUARTER_WATCH_SITE\tturn=20\tplayer=3\tcity=1\tplot=597'
                   '\tevent=completion\tbaseWorking=1\tquarterType=DISTRICT_CSC_TEST')
            def review(turn):
                return f'CSC_LOCAL_CUE_REVIEW\t{turn}\t3\t1\t1\t0'
            (root/'AI_CityBuild.csv').write_text(
                '12,3,NEW CITY,,,DISTRICT_CSC_TEST,Build City District\n'
                '15,3,NEW CITY,,,UNIT_SETTLER,Build City Unit\n'
                '18,3,NEW CITY,,,DISTRICT_CSC_TEST,Build City District\n'
                '19,3,NEW CITY,,CONTRACT 9,SUBMITTED,UNIT_ARCHER,NO_BUILDING,NO_DISTRICT,VALUE 10\n'
                '20,3,NEW CITY,,CONTRACT 3,COMPLETED,NO_UNIT,NO_BUILDING,DISTRICT_CSC_TEST\n'
                '20,3,NEW CITY,,,UNIT_ARCHER,City Defense,CONTRACT 9\n')
            for trace,observed,by_request in [([event,review(20)],0,0),([review(20),event],1,0),
                                              ([review(19),event],1,1)]:
                (root/'Lua.log').write_text('\n'.join([start(10),review(13),review(18),
                                                       *trace,finish(20,10),review(22)]))
                counts=report([root])['next_order']['working_base']
                self.assertEqual((counts['final_selection_matched'],counts['finished_within_two']),(1,1))
                self.assertEqual(counts['reviewed_during_work'],observed)
                self.assertEqual(counts['reviewed_by_submission'],by_request)
                self.assertEqual(counts['median_lead'],1)

    def test_native_csvs_use_only_the_played_side_of_each_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            old=Path(tmp)/'old'
            new=Path(tmp)/'new'
            old.mkdir()
            new.mkdir()
            (old/'orders.csv').write_text('8,builder\n9,unit\n10,discarded\n')
            (new/'orders.csv').write_text('10,repair\n11,market\n')
            (new/'resumed.json').write_text(json.dumps({'prior':str(old),'turn':10}))
            self.assertEqual(list(native_rows(segments(new),'orders.csv')),
                             [['8','builder'],['9','unit'],['10','repair'],['11','market']])
            self.assertEqual(list(native_rows(segments(new,9),'orders.csv')),[['8','builder']])

    def test_bid_absence_is_separate_from_losing_a_submitted_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'source.json').write_text('{"original_ai":[3]}')
            (root/'protocol.json').write_text('{"turn":50}')
            (root/'Lua.log').write_text(start(10)+'\n'+finish(34,10))
            (root/'AI_CityBuild.csv').write_text(
                '11,3,NEW CITY,,CONTRACT 8,SUBMITTED,NO_UNIT,NO_BUILDING,DISTRICT_CAMPUS\n'
                '12,3,NEW CITY,,,UNIT_BUILDER,Build City Improvement\n'
                '13,4,NEW CITY,,,DISTRICT_CSC_TEST,Build City District\n'
                '21,3,NEW CITY,,CONTRACT 9,SUBMITTED,NO_UNIT,NO_BUILDING,DISTRICT_CSC_TEST\n'
                '22,3,NEW CITY,,,DISTRICT_CSC_TEST,Build City District\n')
            data=opening_summary(list(opening_orders(root)))
            early,late=[data[t]['quarters'] for t in (10,25)]
            self.assertEqual((early['neither'],early['neither_with_other_district_request'],
                              early['neither_with_other_selection']),(1,1,1))
            self.assertEqual((late['submitted'],late['selected'],late['completed']),(1,1,1))
            (root/'Lua.log').write_text(start(10)+'\nRH_m028: K232 T21 P3 NEW CITY '
                'DISTRICT_CSC_TEST~00c~5,8~1cl~11~1cm~~1cj~DISTRICT_CAMPUS')
            self.assertEqual([r['horizon'] for r in opening_orders(root)],[10])

    def test_city_review_must_follow_the_event_and_keep_the_same_owner(self):
        def event(turn,plot,phase='completion'):
            return (f'CSC_QUARTER_WATCH_SITE\tturn={turn}\tplot={plot}\tplayer=2\tcity=11'
                    f'\tevent={phase}\tbaseWorking=1')
        def review(turn,city=11):
            return f'CSC_LOCAL_CUE_REVIEW\t{turn}\t2\t{city}\t2\t1'
        lines=[review(5),event(5,8),review(6,12),event(7,9),event(8,9,'ownership-change'),
               review(10),event(12,11,'foundation'),review(12),event(13,14),event(19,16)]
        rows=list(review_delays(lines,{2},30))
        self.assertEqual([(r['plot'],r['wait']) for r in rows],[(8,5),(11,0),(14,None)])
        completions=review_summary(rows)['completion']['working_base']
        self.assertEqual((completions['events'],completions['observed'],completions['five_or_more']),(2,1,1))

    def test_release_needs_the_original_start_and_the_actual_next_foundation(self):
        row='RH_m028: K232 T15 P3 NEW CITY DISTRICT_CSC_TEST~00c~5,8~1cl~5~1cm~~1cj~DISTRICT_INDUSTRIAL_ZONE (+2'
        result=removal_history([start(10),start(10,0),row.replace('K232','K233'),
                                row.replace('~5~1cm','~7~1cm'),row,start(15).replace('5,8','5,7'),
                                start(18).replace('DISTRICT_CSC_TEST','DISTRICT_HARBOR'),start(25)],{3})
        self.assertEqual((result['removed_quarters'],result['quarter_placements']),(1,3))
        event,=result['events']
        self.assertEqual((event['desired'],event['next_foundation'],event['next_turn']),
                         ('DISTRICT_INDUSTRIAL_ZONE','DISTRICT_HARBOR',18))

    def test_reused_tile_and_human_filtered(self):
        starts, done = placements([start(10), start(17), start(21, 0), finish(27, 17)], {3})
        self.assertEqual(len(starts), 2)
        self.assertEqual([done.get(key) for key in starts], [None, 27])

    def test_selection_after_completion_uses_its_own_earlier_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'source.json').write_text('{"original_ai":[3],"map_signature":[74,46,0]}')
            (root/'protocol.json').write_text('{"turn":100}')
            (root/'City_BuildQueue.csv').write_text('')
            (root/'Lua.log').write_text('\n'.join([
                start(10),finish(20,10),
                'CSC_LIGHT_STRATEGY_QUERY\t19\t3\tUNIT_BUILDER',
                'CSC_QUARTER_WATCH_SITE\tturn=20\tplayer=3\tcity=1\tplot=597\tevent=completion\tbaseWorking=1\tquarterType=DISTRICT_CSC_TEST',
                'CSC_LOCAL_CUE_REVIEW\t23\t3\t1\t1\t0']))
            (root/'AI_CityBuild.csv').write_text(
                '19,3,NEW CITY,,CONTRACT 41,SUBMITTED,UNIT_BUILDER,NO_BUILDING,NO_DISTRICT,VALUE 10\n'
                '20,3,NEW CITY,,,PROJECT_OTHER,Default Specialization\n'
                '20,3,NEW CITY,,CONTRACT 21,COMPLETED,NO_UNIT,NO_BUILDING,DISTRICT_CSC_TEST\n'
                '20,3,NEW CITY,,,UNIT_BUILDER,Build City Improvement,CONTRACT 41\n'
                '21,3,NEW CITY,,,BUILDING_OTHER,Default Specialization\n')
            summary=report([root])['next_order']['working_base']
            self.assertEqual(summary['by_item'],{'UNIT_BUILDER':1})
            self.assertEqual((summary['same_turn'],summary['already_submitted']),(1,1))
            self.assertEqual((summary['builder_contracts'],summary['builder_contracts_with_active_read']),(1,1))

    def test_full_window_and_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            current = Path(tmp)
            prior = current/'prior'
            prior.mkdir()
            for folder in (prior, current):
                (folder/'AI_CityBuild.csv').write_text('21,3,NEW CITY,0,0,0\n')
                (folder/'City_BuildQueue.csv').write_text(
                    '28,NEW CITY,4,DISTRICT_CSC_TEST,4,10,0\n'
                    '30,NEW CITY,6,DISTRICT_CSC_TEST,10,10,0\n')
            (current/'source.json').write_text('{"original_ai":[3],"map_signature":[74,46,0]}')
            (current/'protocol.json').write_text('{"turn":150}')
            (current/'resumed.json').write_text(json.dumps(dict(prior=str(prior), turn=71)))
            # The earlier session ends at 70. Starts on 21 and 101 would
            # need observations past the session boundary and endpoint.
            (current/'Lua.log').write_text('\n'.join([
                start(20), finish(30, 20), start(21), start(100), finish(150, 100), start(101)]))
            data = report([current])['quarters']
            self.assertEqual(data['starts'], 2)
            self.assertEqual(data['finished'], {10: 1, 25: 1, 50: 2})
            self.assertEqual(data['matched'], 1)
            self.assertEqual(data['median_to_first_production'], 8)
            self.assertEqual(data['median_first_to_last_inclusive'], 3)
