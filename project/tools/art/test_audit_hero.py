"""Exercise native probe math without requiring Blender, Civ VI or the SDK."""
import unittest
from pathlib import Path

import audit_hero as hero
import audit_quarter_bases as bases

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


class HeroTests(unittest.TestCase):
    def test_surface_position_uv_and_cutout_are_independent(self):
        spec = {"surfaces": {"jamb": [[5, 0, 5], [.25, .25]]},
                "frames": {"jamb": [[5, 0, 5], [.25, .25]]},
                "timber_rect": [0, 0, .5, .5],
                "openings": {"bay": [[5, 0, 5], [0, 1, 0]]}}
        worked = panel(0, .25)
        self.assertEqual(list(hero.architecture_issues(worked, worked, spec)),
                         ["blocked shell opening at bay"])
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
                bed.find("m_position/z").text = "1.328134"
                bed.find("m_scale").text = "0.60"
                errors = " ".join(bases.platform_issues(ast))
                self.assertIn("contact", errors)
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
