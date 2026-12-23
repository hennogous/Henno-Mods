"""Use the saved hall and a small fixture for the external Pantry barrel."""
import unittest
from pathlib import Path

import audit_quarter_bases as bases
from hero_test_assets import asset


MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
HALL = "CSC_APOTHECARIES_Apothecary"


def resolve(name):
    if name != "PROP_Barrel_Classical":
        return asset(name)
    barrel = asset("DIS_COM_Crate")
    # Reproduce the extra state in the Firaxis barrel without needing the SDK.
    groups = next(iter(bases.models(barrel))).find("m_GroupStates")
    extra = asset("DIS_COM_Crate").find(".//m_GroupStates/Element")
    extra.find("m_StateName").set("text", "Unbuilt")
    groups.append(extra)
    return barrel


class HallTests(unittest.TestCase):
    def test_painted_bench_and_extra_mesh_states(self):
        for suffix in ("", "_2"):
            hall = resolve(HALL + suffix)
            spec = bases.profiles()[HALL]
            findings = list(bases.hero_state_issues(MOD, hall, resolve, HALL, spec))
            self.assertEqual(len(findings), 1, findings)
            self.assertIn("Unbuilt", findings[0])
            for model in bases.models(hall):
                for group in model.findall("m_GroupStates/Element"):
                    if (bases.text(group, "m_MeshName") == "TerraceBreakage"
                            and bases.text(group, "m_StateName") == "Pillaged"):
                        bases.field(group, "BurnMaterial").find("m_ObjectName").set("text", "")
            self.assertIn("BurnMaterial", " ".join(
                bases.hero_state_issues(MOD, hall, resolve, HALL, spec)))

    def test_variant_alias_cannot_hide_moved_bench_or_wrong_paint(self):
        spec = bases.profiles()[HALL]
        def compare(reader):
            return " ".join(bases.hero_pair_issues(MOD, HALL, spec, reader, []))

        self.assertNotIn("standard placement", compare(resolve))

        def moved(name):
            ast = resolve(name)
            if name == HALL + "_2":
                bench = next(p for p in bases.points(ast) if bases.entry(p).endswith("_Bench_2"))
                bench.find("m_position/x").text = "0"
            if name == HALL + "_Bench_2":
                return resolve(HALL + "_Bench")
            return ast

        findings = compare(moved)
        self.assertIn("standard placement", findings)
        self.assertIn("expected " + HALL + "_Paint_2", findings)
