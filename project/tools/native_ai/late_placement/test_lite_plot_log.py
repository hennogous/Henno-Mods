"""Reproduce the native city plot log structure without running Civ."""
import tempfile
import unittest
from pathlib import Path

from lite_plot_log import extract, indices, load, restore, set_level


class PlotLogTests(unittest.TestCase):
    def test_select_one_seat_keep_multiple_passes_and_native_zero_index(self):
        lines = [
            '125, 3, CITY, PLOT ANALYSIS LOG',
            '125,3,,29 34, OWNED, Unworked, FOREST, No resource',
            ',,,DISTRICTS, -9999.00, 2.00, 17.50, ',
            ',,,IMPROVEMENTS, 90.75, ',
            ',,,BUILDINGS, 0.00, 5.25, ',
            '125, 1, CITY, PLOT ANALYSIS LOG',
            '125,1,,29 34, OWNED, Unworked, FOREST, No resource',
            ',,,DISTRICTS, 3.00, 4.00, 5.00, ',
            '125, 3, CITY, PLOT ANALYSIS LOG',
            '125,3,,29 34, Unowned, Unworked, FOREST, No resource',
            ',,,DISTRICTS, 9.00, 12.00, 50.00, ',
        ]
        data=list(extract(lines,74,3,'CITY',dict(DISTRICT_FIRST=0,DISTRICT_LAST=2,
                                               IMPROVEMENT_A=0,BUILDING_B=1)))
        self.assertEqual([r['value'] for r in data],[-9999,17.5,90.75,5.25,9,50])
        self.assertEqual({r['plot'] for r in data},{2545})
        self.assertEqual({r['review'] for r in data},{1,2})
        self.assertEqual([r['owned'] for r in data],[True]*4+[False]*2)

    def test_restore_keeps_unrelated_civ_changes(self):
        initial=b'; AICityBuildPlotLog 0\r\nAICityBuildPlotLog  0\r\nOther 2\r\n'
        staged,_=set_level(initial,b'1')
        self.assertIn(b'AICityBuildPlotLog  1',staged)
        with tempfile.TemporaryDirectory() as tmp:
            path,backup=Path(tmp)/'opts',Path(tmp)/'backup'
            backup.write_bytes(initial)
            path.write_bytes(staged.replace(b'Other 2',b'Other 3'))
            restore(path,backup)
            self.assertEqual(path.read_bytes(),initial.replace(b'Other 2',b'Other 3'))
        with self.assertRaises(RuntimeError):
            set_level(initial+initial,b'1')

    def test_indices_come_from_gameinfo(self):
        class Capture:
            def cmd(self,script,context,label):
                self.script=script
                return 'Tuner: CSC_PLOT_INDEX\tBUILDING_B\t4\nTuner: CSC_PLOT_INDEX\tDISTRICT_A\t0\n'
        c=Capture()
        with tempfile.TemporaryDirectory() as tmp:
            indices(c,Path(tmp),['DISTRICT_A','BUILDING_B'])
            self.assertEqual(load(Path(tmp)/'plot-indices.json'),dict(DISTRICT_A=0,BUILDING_B=4))
            self.assertIn("GameInfo.Buildings['BUILDING_B'].Index",c.script)
            with self.assertRaises(RuntimeError):
                indices(c,Path(tmp),['DISTRICT_INVALID;'])
