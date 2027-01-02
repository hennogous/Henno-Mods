"""Compare the complete economy/native graph to the reviewed gameplay hashes.

The 2 January 2027 reference includes Wholesale Trade and Storekeeper. It covers core/Gold, Garden, M&C and replacement
combinations. Update it only after reviewing an intentional gameplay change.
"""
import hashlib
import itertools
import json
from pathlib import Path
import unittest

from population_catalogue_fixture import compile_catalogue


class ConsolidatedSourceTests(unittest.TestCase):
    def test_complete_native_graph_and_economic_catalogue_in_sixteen_configurations(self):
        reference = json.loads(Path(__file__).with_name('consolidation_qa_reference.json').read_text())
        for flags in itertools.product((False, True), repeat=4):
            config = dict(zip(('gold', 'lgd', 'mc', 'uniques'), flags))
            key = ':'.join(str(int(flag)) for flag in flags)
            db = compile_catalogue(**config)
            try:
                for table in reference['tables']:
                    with self.subTest(config=key, table=table):
                        rows = [dict(row) for row in db.execute('SELECT * FROM ' + table)]
                        if table == 'RequirementArguments':
                            # The frozen reference predates the Innkeeper's
                            # functioning Market check. Verify that exact row
                            # before comparing every original requirement.
                            rows.remove({'RequirementId': 'REQ_CSC_CITY_HAS_MARKET',
                                         'Name': 'MustBeFunctioning', 'Value': '1'})
                        if table == 'CSC_TradeRouteChannels':
                            # The frozen two-Quarter catalogue predates the pioneer
                            # columns. Verify their old-channel semantics separately
                            # and retain the original digest for every other field.
                            for row in rows:
                                self.assertIsNone(row.pop('DomesticPlayerProperty'))
                                self.assertEqual(row.pop('MaxBit'), 16)
                        rows.sort(key=lambda row: json.dumps(row, sort_keys=True))
                        digest = hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
                        self.assertEqual(len(rows), reference['cases'][key][table]['rows'])
                        self.assertEqual(digest, reference['cases'][key][table]['sha256'])
            finally:
                db.close()


if __name__ == '__main__':
    unittest.main()
