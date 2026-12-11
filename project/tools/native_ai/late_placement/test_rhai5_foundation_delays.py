"""Check attribution and exposure windows for the Workshop foundation audit."""
import json
from pathlib import Path
import tempfile
import unittest

from rhai5_foundation_delays import placements, removal_history, report


def start(turn, player=3):
    return f'RH_m028: K243 T{turn} P{player} NEW CITY DISTRICT_CSC_TEST~00c~5,8~1ig~1/2'


def finish(turn, original):
    return f'RH_m028: K215 T{turn} P3 DISTRICT_CSC_TEST~00c~5,8~1fu~{original}~1ky~{turn-original}'


class FoundationDelays(unittest.TestCase):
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
            (current/'source.json').write_text('{"original_ai":[3]}')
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
