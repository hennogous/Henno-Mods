"""Exercise native probe math without requiring Blender, Civ VI or the SDK."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

import audit_hero as hero
import audit_quarter_bases as bases
import audit_texture_changes as changes

MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
BASE = "CSC_APOTHECARIES_Herbalist"


def asset(name):
    return bases.xml(MOD / "Assets" / (name + ".ast"))


def panel(x, u):
    # Local XZ square baked at 90 degrees into the tile. The same geometry
    # can either depict the window or carry an incorrect blank panel.
    return hero.Surface({
        "vertices": [
            {"position": [10, 20 + i, j], "uv": [u + i / 40, j / 40], "uv3": [0, 0]}
            for i, j in ((x, 0), (x + 10, 0), (x + 10, 10), (x, 10))
        ],
        "triangles": [[0, 1, 2, 0], [0, 2, 3, 0]],
    }, {"origin": [10, 20, 0], "yaw": 90, "atlas_rect": [.25, 0, .75, .5]})


class TextureTests(unittest.TestCase):
    def test_change_scan_includes_unbound_service_map_and_custom_slot_name(self):
        with TemporaryDirectory() as root:
            path = Path(root)
            (path / "Prop.mtl").write_text(
                '<Material><m_CookParams><m_Values><Element><m_ParamName text="Normal"/>'
                '<m_ObjectName text="PropRelief"/></Element></m_Values></m_CookParams></Material>')
            files = [path / (stem + ".dds") for stem in ("PropRelief", "Roof_B_2", "Roof_AO")]
            entries = list(changes.surfaces(files, {}, path, {}))
            self.assertEqual([(p.stem, slot) for p, slot, *_ in entries],
                             [("PropRelief", "N"), ("Roof_B_2", "B")])

    def test_constant_tilt_gradient_and_noise_are_not_structure(self):
        check = hero.texture_check.measure
        self.assertIn("flat or weak normals", check(Image.new("RGB", (240, 240), (180, 90, 225)),
                                                    "N", "quiet")[1])
        ramp = Image.fromarray(np.tile(np.arange(240, dtype=np.uint8), (240, 1)))
        self.assertIn("weak painted detail", check(ramp, "B", "standard")[1])
        noise = Image.fromarray(np.random.default_rng(42).integers(256, size=(480, 480, 3), dtype=np.uint8))
        for slot in ("B", "N"):
            self.assertIn("detail lost under filtering", check(noise, slot, "standard")[1])

    def test_busy_neighbour_cannot_rescue_missing_cell(self):
        c = hero.texture_check
        profile = {"grid": [2, 1], "cells": [["left", "standard"], ["right", "standard"]]}
        with TemporaryDirectory() as root:
            path = Path(root) / "atlas.png"
            bars = np.tile(np.arange(240) // 24 % 2 * 120 + 80, (240, 1))
            Image.fromarray(np.hstack((bars, bars * 0)).astype("uint8")).save(path)
            for slot in ("B", "N"):
                result = c.audit(path, slot, profile)
                self.assertEqual(len(result["findings"]), 2)
                self.assertTrue(all("right" in message for message in result["findings"]))
            with self.assertRaises(ValueError):
                list(c.regions(dict(profile, grid=[3, 1])))


class HeroTests(unittest.TestCase):
    def test_roof_scale_on_each_axis_and_state(self):
        spec = {"roof_uv": {"rect": [0, 0, .5, .5], "span": 20, "triangles": [2, 2]}}
        worked, shell = panel(0, .25), panel(0, .25)
        self.assertEqual(list(hero.roof_issues(worked, shell, spec)), [])
        shell.uv[:, 0] *= .5
        self.assertIn("CON+PIL roof UV stretch", next(hero.roof_issues(worked, shell, spec)))
        shell.uv[:, 0] = 0
        self.assertIn("collapsed", next(hero.roof_issues(worked, shell, spec)))
        worked.uv[0, 0] = .6
        self.assertIn("Worked roof has", next(hero.roof_issues(worked, shell, spec)))

    def test_hero_requires_texture_profile(self):
        spec = bases.profiles()[BASE]
        self.assertIn("missing B and N", next(hero.palette_issues(MOD, dict(spec, texture_profile=None))))

    def test_surface_position_uv_and_cutout_are_independent(self):
        spec = {"surfaces": {"jamb": [[5, 0, 5], [.25, .25]]},
                "frames": {"jamb": [[5, 0, 5], [.25, .25]]},
                "timber_rect": [0, 0, .5, .5],
                "openings": {"bay": [[5, 0, 5], [0, 1, 0]]}}
        worked = panel(0, .25)
        self.assertEqual(list(hero.architecture_issues(worked, worked, spec)),
                         ["blocked shell opening at bay"])
        spec["shell_timber_contacts"] = {"corner": [5, 0, 5], "gap": [5, 1, 5]}
        self.assertEqual(list(hero.architecture_issues(worked, worked, spec)),
                         ["missing CON+PIL timber at gap", "blocked shell opening at bay"])
        del spec["shell_timber_contacts"]
        wrong = list(hero.architecture_issues(worked, panel(0, .35), spec))
        self.assertIn("CON+PIL UV mismatch at jamb", wrong)
        shifted = list(hero.architecture_issues(worked, panel(12, .25), spec))
        self.assertIn("CON+PIL missing surface at jamb", shifted)
        self.assertIn("missing timber frame at jamb", shifted)
        self.assertNotIn("blocked shell opening at bay", shifted)

    def test_platform_uses_actual_parent_and_footprint(self):
        for era in ("Ancient", "Classical"):
            for n in ("01", "02"):
                ast = asset(f"CSC_APOTHECARIES_{era}_Base_{n}")
                self.assertEqual(list(bases.platform_issues(ast)), [])
                bed = next(p for p in bases.points(ast)
                           if bases.entry(p).endswith("_HerbBed") and bases.position(p)[0] < -200)
                # Test vertical contact independently from the footprint.
                for z in ("1.350000", "1.140000"):
                    bed.find("m_position/z").text = z
                    errors = " ".join(bases.platform_issues(ast))
                    self.assertIn("contact", errors)
                    self.assertNotIn("overhang", errors)
                bed.find("m_position/z").text = "1.153680"
                bed.find("m_scale").text = "0.60"
                errors = " ".join(bases.platform_issues(ast))
                self.assertNotIn("contact", errors)
                self.assertIn("overhang", errors)

    def test_service_delivery_smoke_and_debris(self):
        ast = asset(BASE + "_2")
        next(ast.iter("m_FXName")).set("text", "")
        for p in bases.points(ast):
            if bases.entry(p).endswith("_Cart"):
                p.find("m_position/y").text = "0"
            if bases.text(p) == "Debris_WestRoof":
                p.find("m_orientation/z").text = "0"
        errors = " ".join(bases.hero_state_issues(MOD, ast, asset, BASE, bases.profiles()[BASE]))
        for marker in ("smoke trigger", "delivery moved", "Debris_WestRoof"):
            self.assertIn(marker, errors)

    def test_missing_service_variant_and_moved_prop(self):
        def changed(name):
            ast = asset(name)
            if name == BASE + "_2":
                bases.points(ast)[0].find("m_position/x").text = "0"
            return ast
        errors = " ".join(bases.hero_pair_issues(MOD, BASE, bases.profiles()[BASE], changed, []))
        self.assertIn("Landmark variants", errors)
        self.assertIn("standard placement", errors)


if __name__ == "__main__":
    unittest.main()
