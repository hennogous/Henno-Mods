"""Exercise native probe math without requiring Blender, Civ VI or the SDK."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

import audit_hero as hero
import audit_quarter_bases as bases
import audit_texture_changes as changes
from hero_test_assets import asset

MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
BASE = "CSC_APOTHECARIES_Herbalist"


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
    def test_glow_needs_receiving_wall_geometry(self):
        wall = panel(0, 0)
        probes = {"window": [(5, 6), (8, 6), (12, 6)]}
        walls = np.ones(4, dtype=bool)
        # UV3 collapsed to the dark reserve, then a continuous wall projection.
        self.assertTrue(list(hero.spill_issues(wall, probes, walls)))
        wall.uv3 = np.array([[7, 1], [16, 1], [16, 11], [7, 11]]) / 512
        self.assertFalse(list(hero.spill_issues(wall, probes, walls)))
        self.assertTrue(list(hero.spill_issues(wall, probes, ~walls)))

    def test_glow_survives_filtering(self):
        rgb = np.zeros((16, 32, 3), dtype=np.uint8)
        probes = {"window": [(5, 8), (14, 8), (25, 8)]}
        rgb[:, :10] = [180, 118, 38]
        self.assertTrue(list(hero.falloff_issues(rgb, probes)))
        rgb[8, 14] = [42, 28, 8]
        self.assertEqual(len(list(hero.falloff_issues(rgb, probes))), 1)
        rgb[:, 10:20] = [42, 28, 8]
        self.assertFalse(list(hero.falloff_issues(rgb, probes)))

    def test_gloss_is_local_and_ordered(self):
        profile = {"grid": [2, 1], "cells": [["glaze", "standard"], ["wall", "standard"]],
                   "gloss_pairs": [["glaze", "wall", 24]]}
        with TemporaryDirectory() as root:
            path = Path(root) / "gloss.png"
            def audit(glaze, wall):
                sheet = Image.new("L", (128, 64), 230)
                sheet.paste(glaze, (0, 0, 32, 64))
                sheet.paste(wall, (32, 0, 64, 64))
                sheet.save(path)
                return hero.texture_check.audit(path, "G", profile, (0, 0, .5, 1))["findings"]
            self.assertIn("flat", audit(38, 38)[0])
            self.assertIn("glaze vs wall", audit(32, 96)[0])
            self.assertEqual(audit(96, 32), [])

    def test_state_ao_checks_lower_faces_and_shared_samples(self):
        sheet = np.tile(np.arange(32, dtype=np.uint8) * 7, (32, 1))
        def wall(offset):
            return {
                "vertices": [{"position": [x, 0, z], "uv2": [(offset + x)/32, (10 + z)/32]}
                             for z in (-8, 0, 8) for x in (0, 6)],
                "triangles": [[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4]],
            }
        meshes = {"Worked": wall(2), "CON+PIL": wall(11)}
        def findings():
            return list(hero.state_ao_issues(meshes, sheet, [0, 0, 1, 1]))
        self.assertEqual(findings(), [])
        sheet[:10, 11:] = 255
        self.assertEqual(findings(), ["CON+PIL flat or missing footings AO"])
        meshes["CON+PIL"] = wall(2)
        self.assertIn("CON+PIL reuses intact AO sample positions", findings())

    def test_continuous_foundation_samples_only_buried_texels(self):
        sheet = np.tile(np.arange(32, dtype=np.uint8) * 7, (32, 1))
        wall = {"vertices": [{"position": [x, 0, z], "uv2": [x/32, (10+z)/32]}
                             for z in (-4, 12) for x in (2, 14)],
                "triangles": [[0, 1, 2], [1, 3, 2]]}
        def findings():
            return list(hero.state_ao_issues({"Worked": wall}, sheet, [0, 0, 1, 1]))
        self.assertEqual(findings(), [])
        sheet[:10] = 255
        self.assertEqual(findings(), ["Worked flat or missing footings AO"])
        for vertex in wall["vertices"]:
            vertex["position"][2] += 5
        self.assertEqual(findings(), ["Worked flat or missing footings AO"])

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
    def test_interior_rejects_reversed_face(self):
        lining = {"wall": [[3, -1, 7], [0, 1, 0], 1]}
        spec = {"service_portal": {"outward": [-1, 0, 0], "clear": [], "posts": {}, "lining": lining}}
        wall = panel(0, .25)
        self.assertFalse(list(hero.portal_issues(wall, spec, "Worked")))
        lining["wall"] = [[3, 1, 7], [0, -1, 0], 1]
        self.assertIn("inward-facing", next(hero.portal_issues(wall, spec, "Worked")))

    def test_doorway_clearance_and_surviving_posts(self):
        door = {"outward": [0, 1, 0], "depth": 2, "clear": [[5, -1, 5]],
                "posts": {"jamb": [5, 0, 5], "corner": [25, 0, 5]}}
        spec = {"service_portal": door, "timber_rect": [0, 0, .5, .5]}
        issues = list(hero.portal_issues(panel(0, .25), spec, "Worked"))
        self.assertEqual(len(issues), 2)
        self.assertIn("obstructed", issues[0])
        self.assertIn("corner", issues[1])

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
        self.assertIn("missing B, N and G", next(hero.palette_issues(MOD, dict(spec, texture_profile=None))))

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

    def test_alchemist_apron_survives_every_state(self):
        base = "CSC_APOTHECARIES_Alchemist"
        spec = bases.profiles()[base]
        for suffix in ("", "_2"):
            ast = asset(base + suffix)
            apron, = [m for m in bases.models(ast) if bases.text(m, "m_GeoName") == spec["wear"]]
            self.assertEqual(bases.visible(apron), {"Worked", "Unworked", "Construction", "Pillaged", "Unbuilt"})
            for group in apron.findall("m_GroupStates/Element"):
                with self.subTest(variant=suffix, state=bases.text(group, "m_StateName")):
                    flag = bases.field(group, "Visible").find("m_bValue")
                    flag.text = "false"
                    errors = " ".join(bases.hero_state_issues(MOD, ast, asset, base, spec))
                    self.assertIn(spec["wear"], errors)
                    flag.text = "true"

    def test_native_scaffolds_alongside_embedded_group(self):
        base = "CSC_APOTHECARIES_Alchemist"
        spec = bases.profiles()[base]
        ast = asset(base)
        self.assertFalse(list(bases.hero_state_issues(MOD, ast, asset, base, spec)))

        def leaking(name):
            child = asset(name)
            if name == "PROP_Scaffold_A":
                child.find(".//m_StateName").set("text", "Pillaged")
            return child

        errors = " ".join(bases.hero_state_issues(MOD, ast, leaking, base, spec))
        self.assertIn("Construction-only scaffold", errors)
        point = next(p for p in bases.points(ast) if bases.entry(p) == "PROP_Scaffold_A")
        point.find(".//m_EntryName").set("text", "")
        errors = " ".join(bases.hero_state_issues(MOD, ast, asset, base, spec))
        self.assertIn("check occupation props", errors)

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

    def test_tailor_crate_uses_saved_scale_in_each_appearance(self):
        base = "CSC_TAILORS_Tailor"
        profile = bases.profiles()[base]
        for variant in (None, base, base + "_2"):
            def changed(name):
                ast = asset(name)
                if name == variant:
                    point = next(p for p in bases.points(ast) if bases.text(p) == "Orders")
                    point.find("m_scale").text = "0.61"
                return ast
            errors = " ".join(bases.hero_pair_issues(MOD, base, profile, changed, []))
            self.assertEqual("standard placement" in errors, variant is not None)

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
