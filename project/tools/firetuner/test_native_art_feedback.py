"""Offline tests. Never start or attach to Civ."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PIL import Image

import native_art_feedback as probe


class ArtFeedbackTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.out = Path(area.name)

    def test_plot_labels_determine_order(self):
        data = 'ART_PLOT 2 50 20 -1 -1\nART_PLOT 1 54 22 3 -1'
        self.assertEqual(probe.read_targets(data), [(54, 22), (50, 20)])
        with self.assertRaises(RuntimeError):
            probe.read_targets(data.replace('54 22', '50 20'))

    def test_autosaves(self):
        before = self.out / 'auto-before'
        auto = self.out / 'auto'
        before.mkdir()
        auto.mkdir()
        (before / 'AutoSave_0001.Civ6Save').write_bytes(b'old')
        (before / 'AutoSave_0002.Civ6Save').write_bytes(b'older')
        (before / 'prev').mkdir()
        (before / 'prev/AutoSave_0001.Civ6Save').write_bytes(b'prior game')
        (auto / 'prev').mkdir()
        (auto / 'prev/AutoSave_0001.Civ6Save').write_bytes(b'old')
        (auto / 'prev/AutoSave_0002.Civ6Save').write_bytes(b'older')
        (auto / 'AutoSave_0001.Civ6Save').write_bytes(b'test')
        probe.restore_autosaves(auto, self.out)
        self.assertEqual(probe.env.manifest(auto), probe.env.manifest(before))
        saved = self.out / 'auto-probe/AutoSave_0001.Civ6Save'
        self.assertEqual(saved.read_bytes(), b'test')

    def test_maximum_zoom_after_pan(self):
        controller = Mock()
        controller.cmd.return_value = 'ART_ZOOM\t4.7683715820313e-07'
        with patch.object(probe.time, 'sleep'), patch.object(probe, 'capture') as capture:
            probe.frame(controller, self.out, 'PlotInfo', 'detail', (50, 20), 0, uhd=True)
        pan, zoom, read = controller.cmd.call_args_list
        self.assertIn('UI.LookAtPlot(50,20)', pan.args[0])
        self.assertIn('UI.SetMapZoom(0)', zoom.args[0])
        self.assertIn('UI.GetMapZoom()', read.args[0])
        self.assertEqual(capture.call_args.args[-2], (3840, 2160))
        self.assertLess(capture.call_args.args[-1]['actual'], .000001)

    def test_non_ancient_start_requires_matching_turn(self):
        auto = self.out / 'auto'
        auto.mkdir()
        (self.out / 'auto-before').mkdir()
        save = auto / 'AutoSave_0136.Civ6Save'
        save.write_bytes(b'medieval')
        with self.assertRaisesRegex(RuntimeError, 'Unexpected changes'):
            probe.restore_autosaves(auto, self.out)
        self.assertTrue(save.exists())
        probe.restore_autosaves(auto, self.out, start_turn=136)
        self.assertEqual((self.out / 'auto-probe' / save.name).read_bytes(), b'medieval')

    def test_camera_profile_rejects_unexpected_mods(self):
        with patch.object(probe.env, 'flags', return_value={
            'mods': {probe.env.CSC: True, probe.CAMERA_ID: True, 'extra': True}
        }), self.assertRaisesRegex(RuntimeError, 'Unexpected camera profile'):
            probe.enable_camera(Mock(), self.out)

    def test_preview_uses_era_and_mill_before_bakery(self):
        controller = Mock()
        controller.cmd.return_value = 'ART_PLOT 2 50 20\nART_PLOT 1 54 22'
        with patch.object(probe, 'frame', return_value={}), \
                patch.object(probe, 'capture', return_value={}), \
                patch.object(probe, 'write_json') as write:
            probe.preview(controller, self.out, 'PlotInfo')
        states = write.call_args.args[1]['frames']
        self.assertIn(dict(game_era='ANCIENT', heroes=[]), states)
        self.assertIn(dict(game_era='MEDIEVAL', heroes=['WIND_MILL', 'BAKERY']), states)
        self.assertIn(dict(game_era='RENAISSANCE', heroes=['WIND_MILL', 'BAKERY', 'CAFE']), states)
        for state in states:
            if 'BAKERY' in state.get('heroes', []):
                self.assertEqual(state['heroes'][0], 'WIND_MILL')

    def test_capture_requires_one_new_file(self):
        controller = Mock()
        sample = Image.new('RGB', (2, 1))
        sample.putpixel((0, 0), (255, 255, 255))
        sample.save(self.out / 'Civ6Screen0000.tga')

        def emit(*args):
            sample.save(self.out / 'Civ6Screen0001.tga')

        def ambiguous(*args):
            for number in [2, 3]:
                sample.save(self.out / f'Civ6Screen000{number}.tga')

        with patch.object(probe, 'SHOTS', self.out), patch.object(probe.time, 'sleep'):
            controller.cmd.side_effect = emit
            result = probe.capture(controller, self.out, 'ok', 'PlotInfo', sample.size)
            self.assertEqual(Path(result['path']).name, 'Civ6Screen0001.tga')
            controller.cmd.side_effect = ambiguous
            with self.assertRaisesRegex(RuntimeError, 'Ambiguous'):
                probe.capture(controller, self.out, 'bad', 'PlotInfo', sample.size)


if __name__ == '__main__':
    unittest.main()
