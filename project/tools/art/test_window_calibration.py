"""Use synthetic panes so the regression tests need no Firaxis files."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import window_calibration as light


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.rgb = np.zeros((512, 512, 3), dtype=np.uint8)
        self.spec = {"light_rect": [.5, 0, .75, .25],
                     "equipment_light_rect": [.5, .125, .625, .25]}
        self.shops = [{"core": .205, "filtered_p95": .149}] * 4
        self.glass = self.rgb[12:32, 270:286]
        self.glass[:] = [152, 103, 35]

    def compare(self):
        return light.compare(self.rgb, self.spec, self.shops)

    def test_equipment_and_neighbour_do_not_supply_window_light(self):
        expected, issues = self.compare()
        self.assertFalse(issues)
        self.rgb[78:102, 278:300] = [255, 96, 7]
        self.rgb[:128, :256] = [255, 150, 45]
        self.assertEqual(self.compare(), (expected, []))
        self.glass[:] = 0
        with self.assertRaisesRegex(ValueError, "no measurable"):
            self.compare()

    def test_old_bright_loft_and_dim_panes_fail(self):
        for colour in ([190, 138, 65], [70, 42, 10]):
            self.glass[:] = colour
            errors = self.compare()[1]
            self.assertTrue(any("core" in s for s in errors))
            self.assertTrue(any("filtered_p95" in s for s in errors))

    def test_mask_must_survive_filtering(self):
        self.glass[:] = 0
        self.glass[3, 5] = [152, 103, 35]
        errors = self.compare()[1]
        self.assertEqual(len(errors), 1)
        self.assertIn("filtered_p95", errors[0])

    def test_clipping_and_missing_reference_are_reported(self):
        self.glass[4, 3] = 255
        self.assertIn("clipped window highlights", self.compare()[1])
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            errors = light.audit(path, path, "sample", self.spec, path)
            self.assertIn("DIS_COM_Base_E.dds", errors[0])
            self.assertTrue((path / "sample-window-calibration.json").is_file())


if __name__ == "__main__":
    unittest.main()
