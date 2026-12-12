"""Verify that primary-only offers remain visible even when the second slot stays empty."""
import json
from pathlib import Path
import tempfile
import unittest

from rhai5_saved_building_replay import archive_building_trees, compare


class BuildingObservationTest(unittest.TestCase):
    def test_primary_cue_recommendation_and_actual_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            pair=Path(tmp)/'replay'
            pair.mkdir()
            (pair.parent/'source.json').write_text(json.dumps({'original_ai':[1]}))
            for arm in ('one','two'):
                folder=pair/arm
                folder.mkdir()
                inputs=dict(save='same',start=150,end=151,source_script='base',sql='same',
                            script='base' if arm=='one' else 'extended')
                (folder/'result.json').write_text(json.dumps({'inputs':inputs}))
                (folder/'inputs.json').write_text(json.dumps(inputs))
                (folder/'AI_CityBuild.csv').write_text(
                    '150, 1, Kerma, , , PROJECT_CAMPUS, Default Specialization, , , Value 1800\n')
                (folder/'City_BuildQueue.csv').write_text('150, Kerma, 0, PROJECT_CAMPUS\n')
                (folder/'Lua.log').write_text(
                    'PlotInfo: CSC_MILESTONE_SERVICE_END\t150\t0\t0\n'
                    'PlotInfo: CSC_BUILD_TIPS\t150\t1\t5\t2\n'
                    'PlotInfo: CSC_BUILD_TIP\t150\t1\t5\t1\tPROJECT_CAMPUS\t1800\n'
                    'PlotInfo: CSC_BUILD_TIP\t150\t1\t5\t2\tBUILDING_WORKSHOP\t720\n'
                    'PlotInfo: CSC_BUILDING_COMPETITION\t150\t1\t5\tKerma\tBUILDING_WORKSHOP\t'
                    'BUILDING_WORKSHOP\t-\ttrue\t12\tfalse\n'
                    'PlotInfo: CSC_BUILDING_COMPETITION_SAMPLE\t150\n')
            report=compare(pair)
            self.assertEqual(report['distinct_secondary_offers'],0)
            for row in report['building_comparisons']:
                self.assertEqual(row['primary_turns'],1)
                self.assertEqual(row['selected_items'][0][1],'PROJECT_CAMPUS')
                self.assertEqual(row['native_recommendations'][150][1]['score'],720)
                self.assertEqual(row['submissions'],[])
            source=pair/'trees.csv'
            source.write_text('turn,player,system,tree,result,node,data\n'
                              '150, 1, City Kerma, Build City Building, SUCCESS, Decode Trigger, Building: Wall\n'
                              '150, 1, Operation, Build City Improvement, SUCCESS, Other, Builder\n'
                              '150, 1, City Ixta, Build City District, SUCCESS, Decode Trigger, Holy Site\n'
                              '151, 0, City Patna, Build City Building, SUCCESS, Other, Wall\n')
            out=pair/'building-trees.csv'
            archive_building_trees(source,out,{1},150,151)
            self.assertEqual(len(out.read_text().splitlines()),2)
            self.assertIn('Decode Trigger',out.read_text())
            archive_building_trees(source,out,{1},150,151,district_requests=True)
            self.assertEqual(len(out.read_text().splitlines()),3)
            self.assertIn('Holy Site',out.read_text())
