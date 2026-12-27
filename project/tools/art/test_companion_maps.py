"""Regression checks for per-building atlas reviews."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

import companion_maps as maps


class CompanionReview(unittest.TestCase):
    def test_digest_tracks_cell_mips_only(self):
        header = np.zeros(32, dtype="<u4")
        header[[3, 4, 7, 22]] = [1024, 1024, 11, 8]
        data = bytearray(header.tobytes()) + bytearray(sum(4**i for i in range(11)))
        data[:4] = b"DDS "
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"M.dds"

            def fingerprint():
                path.write_bytes(data)
                return maps.digest(path, (0, 0, .5, .5), "M")

            old = fingerprint()
            data[128 + 512] = 100  # neighbour
            data[-2] = 90          # storage in the 2x2
            data[-1] = 12          # shared tail
            self.assertEqual(old, fingerprint())
            data[-5] = 20          # this hero in the 2x2
            self.assertNotEqual(old, fingerprint())
            data.pop()
            with self.assertRaises(ValueError):
                fingerprint()

    def test_individual_map_changes_require_review(self):
        names = {s: "atlas_" + s for s in ("B", "B_2", "N", "G", "M")}
        spec = {"quarter_atlas": True, "building": "test"}
        with patch.object(maps, "bindings", return_value=names), \
                patch.object(maps, "snapshot", return_value=names):
            for key, name in names.items():
                with self.subTest(slot=key):
                    prior = {**names, key: "old"}
                    failures = list(maps.issues(None, spec, {name.casefold()}, candidate=prior))
                    self.assertIn(f"changed {key} since", failures[0])
                    self.assertFalse(list(maps.issues(None, spec, {"other"}, candidate=prior)))
            self.assertFalse(list(maps.issues(None, spec, candidate=names)))
            self.assertIn("needs a reviewed", next(maps.issues(None, spec)))

    def test_metalness_checks_materials_even_on_new_reviews(self):
        profile = {"grid": [3, 1], "cells": [["brass", ""], ["door", ""], ["glass", ""]]}
        rules = {"metal": ["brass"], "fittings": ["door"]}
        cell = np.zeros((16, 48), dtype=np.uint8)
        cell[:, :16] = 175
        cell[4, 20] = 180
        self.assertFalse(list(maps.metalness_issues(cell, profile, rules)))
        cell[:, :32] = 0
        cell[:, 32:] = 14
        failures = list(maps.metalness_issues(cell, profile, rules))
        self.assertEqual([x.split()[0] for x in failures], ["brass", "door", "glass"])

    def test_gloss_needs_registered_detail(self):
        roof = np.random.default_rng(42).integers(50, 180, (64, 64), dtype=np.uint8)
        paint = Image.fromarray(roof)
        rect = (0, 0, 1, 1)
        self.assertGreater(maps.roof_alignment(paint, Image.fromarray(roof + 20), rect), .95)
        shifted = Image.fromarray(np.roll(roof, 7, axis=1))
        self.assertLess(maps.roof_alignment(paint, shifted, rect), .4)
        self.assertEqual(maps.roof_alignment(paint, Image.new("L", paint.size, 80), rect), 0)
