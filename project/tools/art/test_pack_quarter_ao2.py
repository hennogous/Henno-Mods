"""Verify isolation even when a sibling cell has hand-authored mipmaps."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

import pack_quarter_ao2 as ao


class QuarterAO(unittest.TestCase):
    def test_replace_one_cell_through_2x2(self):
        template = ao.TEX / "CSC_Atlas_AO2_APOTHECARIES.dds"
        header = template.read_bytes()[:128]
        with TemporaryDirectory() as folder, patch.object(ao, "TEX", Path(folder)):
            root = Path(folder)
            source = root / "bake.png"
            Image.new("RGB", (1024, 1024), (80, 80, 80)).save(source)
            (root / template.name).write_bytes(template.read_bytes())
            (root / template.with_suffix(".tex").name).write_bytes(template.with_suffix(".tex").read_bytes())
            # A different constant per mip detects unintended regeneration.
            levels = [np.full((1024 >> i, 1024 >> i), 4 * i, np.uint8) for i in range(11)]
            target = root / "CSC_Atlas_AO2_APOTHECARIES.dds"
            target.write_bytes(header + b"".join(level.tobytes() for level in levels))
            for cell in range(4):
                with self.subTest(cell=cell):
                    ao.pack(source, root / "out", "APOTHECARIES", cell)
                    y, x = divmod(cell, 2)
                    expected = bytearray(header)
                    for level in levels[:-1]:
                        size = len(level) // 2
                        result = level.copy()
                        result[y*size:(y+1)*size, x*size:(x+1)*size] = 80
                        expected.extend(result.tobytes())
                    expected.append((3 * 36 + 80) // 4)
                    self.assertTrue((root / "out" / target.name).read_bytes() == expected)
