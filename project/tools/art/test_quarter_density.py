"""Check state-specific hex bounds without loading game art."""

import unittest
from unittest.mock import patch

import numpy as np

from quarter_density import Guide


class BoundsTests(unittest.TestCase):
    def test_construction_equipment_beyond_raster(self):
        hull = [(0, 369), (-320, 185), (-320, -185), (0, -369), (320, -185), (320, 185)]
        vertices = [{"position": [x, y, 0]} for x, y in hull]
        with patch("quarter_density.read", return_value={"meshes": [{"vertices": vertices}]}):
            guide = Guide(None)
        job = {"state": "Construction", "assets": {"root": {"id": "Test_Base_01"}}}
        piece = np.array([[[0, 0, 1], [10, 0, 1], [0, 10, 1]]])
        parts = [
            ("base/inside", "Stone", piece),
            ("base/edge", "Stone", piece + [315, 0, 0]),
            ("base/remote", "Stone", piece + [900, 0, 0]),
            ("base/buried", "Stone", piece + [900, 0, -5]),
        ]
        with patch("quarter_density.instances", return_value=parts):
            with self.assertRaises(ValueError):
                guide.measure(job, "root")
            bounds = guide.measure(job, "root", bounds_only=True)
        self.assertEqual(bounds["outside"], ["base/edge", "base/remote"])
        self.assertEqual(len(bounds["gaps"]), 6)
        self.assertNotIn("solid_pct", bounds)


if __name__ == "__main__":
    unittest.main()
