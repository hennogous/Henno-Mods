"""Check the package and expansion evidence used for multi-map Lite comparisons."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from service_campaign_results import expansion, policy_identity, sha


class Campaign(unittest.TestCase):
    def test_different_lua_is_a_different_policy_even_on_the_same_connector(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/'lite-release'
            folder.mkdir()
            path=folder/'candidate.lua'
            path.write_bytes(b'old')
            protocol=dict(gameplay_sha256=None,active_sha256='same',lite_release={path.name:sha(path)})
            old=policy_identity(root,protocol)
            path.write_bytes(b'new')
            with self.assertRaises(RuntimeError):
                policy_identity(root,protocol)
            protocol['lite_release']={path.name:sha(path)}
            self.assertNotEqual(old,policy_identity(root,protocol))

    def test_expansion_handles_a_reload_an_observer_and_an_ambiguous_city(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            before=root/'original'
            before.mkdir()
            (root/'source.json').write_text(json.dumps({'original_ai':[1,2]}))
            (root/'resumed.json').write_text(json.dumps({'turn':50,'prior':str(before)}))
            (root/'full-census-50.json').write_text(json.dumps(dict(turn=50,phase='start',
                rows=[['CITY','1\t72'],['CITY','0\t101'],['END','50\t2']])))
            for folder in (before,root):
                (folder/'AI_CityBuild.csv').write_text(
                    '46,1,Capital,,,UNIT_SETTLER,Op\n49,1,Port,,,UNIT_SETTLER,Op\n'
                    '50,0,Observer,,,UNIT_SETTLER,Op\n50,2,Port,,,UNIT_BUILDER,Op\n'
                    '51,1,FAITH PURCHASE,,,UNIT_SETTLER,Op\n')
                (folder/'City_BuildQueue.csv').write_text(
                    '48,Capital,5,UNIT_SETTLER,35,40\n49,Capital,6,UNIT_SETTLER,41,40\n'
                    '50,Port,9,UNIT_SETTLER,42,40\n51,Observer,10,UNIT_SETTLER,50,40\n')
            result=expansion(root)
            self.assertEqual(result['players']['1'],dict(cities={50:1},selected=2,purchases=1,reached_cost=1))
            self.assertEqual(result['players']['2']['cities'],{50:0})
            self.assertEqual(result['unresolved_cost_crossings'],1)
            (before/'City_BuildQueue.csv').rename(before/'archived.csv')
            self.assertFalse(expansion(root)['production_observed'])
