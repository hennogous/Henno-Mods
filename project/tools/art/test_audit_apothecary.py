"""Verify the saved hall, shared Worked barrel and shared bench."""
import unittest
from pathlib import Path

import audit_quarter_bases as bases
from hero_test_assets import asset


MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
HALL = "CSC_APOTHECARIES_Apothecary"


def resolve(name):
    return asset(name)


class HallTests(unittest.TestCase):
    def test_shared_bench_and_extra_mesh_states(self):
        bench = HALL + "_Bench"
        registry = bases.xml(MOD / "XLPs/CSC_Tilebases.xlp")
        entries = [bases.text(e, "m_ObjectName") for e in registry.findall("m_Entries/Element")]
        self.assertEqual(entries.count(bench), 1)
        self.assertNotIn(bench + "_2", entries)
        model, = bases.models(resolve(bench))
        self.assertEqual(bases.text(model, "m_GeoName"), bench)
        self.assertEqual(bases.visible(model), {"Worked", "Unworked"})
        for group in model.findall("m_GroupStates/Element"):
            if bases.text(group, "m_StateName") in ("Worked", "Unworked"):
                self.assertEqual(bases.text(bases.field(group, "Material"), "m_ObjectName"),
                                 "CSC_APOTHECARIES_NE")
        for suffix in ("", "_2"):
            hall = resolve(HALL + suffix)
            point, = [p for p in bases.points(hall) if bases.entry(p) == bench]
            self.assertEqual(bases.text(bases.field(point, "TerrainFollowMode"), "m_Value"),
                             "Pivot Height")
            spec = bases.profiles()[HALL]
            findings = list(bases.hero_state_issues(MOD, hall, resolve, HALL, spec))
            self.assertEqual(findings, [])
            for model in bases.models(hall):
                for group in model.findall("m_GroupStates/Element"):
                    if (bases.text(group, "m_MeshName") == "TerraceBreakage"
                            and bases.text(group, "m_StateName") == "Pillaged"):
                        bases.field(group, "BurnMaterial").find("m_ObjectName").set("text", "")
            self.assertIn("BurnMaterial", " ".join(
                bases.hero_state_issues(MOD, hall, resolve, HALL, spec)))

    def test_service_cannot_move_the_shared_bench(self):
        spec = bases.profiles()[HALL]
        def compare(reader):
            return " ".join(bases.hero_pair_issues(MOD, HALL, spec, reader, []))

        self.assertNotIn("standard placement", compare(resolve))

        def moved(name):
            ast = resolve(name)
            if name == HALL + "_2":
                bench = next(p for p in bases.points(ast) if bases.entry(p) == HALL + "_Bench")
                bench.find("m_position/x").text = "0"
            return ast

        findings = compare(moved)
        self.assertIn("standard placement", findings)
