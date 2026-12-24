"""Verify custom supplies and burn on both native appearances, without the SDK."""
import unittest
from pathlib import Path

import audit_quarter_bases as bases
from hero_test_assets import asset


MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"


class ShellStockTests(unittest.TestCase):
    def test_scaffold_or_damage_alone_cannot_cover_both_roles(self):
        hero = "CSC_APOTHECARIES_Herbalist"
        spec = bases.profiles()[hero]
        for key in ("construction_supplies", "breakage"):
            for bad in ([], ["Scaffolding"], ["RackBreakage", "YardStock"]):
                with self.subTest(key=key, bad=bad):
                    self.assertTrue(list(bases.shell_group_issues(hero, {**spec, key: bad})))

    def test_supplies_and_breakage_in_both_appearances(self):
        for name in ("Herbalist", "Apothecary", "Alchemist"):
            base = "CSC_APOTHECARIES_" + name
            spec = bases.profiles()[base]
            self.assertEqual(list(bases.shell_group_issues(base, spec)), [])
            expected = {base + "_Shell": {"Construction", "Pillaged"}}
            expected.update({k: {"Construction"} for k in spec["construction_supplies"]})
            expected.update({k: {"Pillaged"} for k in spec["breakage"]})
            for suffix in ("", "_2"):
                ast = asset(base + suffix)
                seen = {key: [] for key in expected}
                for model in bases.models(ast):
                    for row in model.findall("m_GroupStates/Element"):
                        mesh = bases.text(row, "m_MeshName")
                        if mesh not in expected:
                            continue
                        state = bases.text(row, "m_StateName")
                        if bases.field(row, "Visible").findtext("m_bValue") != "true":
                            continue
                        seen[mesh].append(state)
                        burn = bases.field(row, "BurnMaterial").find("m_ObjectName")
                        wanted = "DefaultBurnMaterial" if state == "Pillaged" else ""
                        self.assertEqual(burn.get("text"), wanted, (name, suffix, mesh, state))
                        burn.set("text", "" if wanted else "DefaultBurnMaterial")
                        issues = bases.hero_state_issues(MOD, ast, asset, base, spec)
                        self.assertTrue(any("BurnMaterial" in msg and mesh in msg and state in msg
                                            for msg in issues), (name, suffix, mesh, state))
                        burn.set("text", wanted)
                for key, states in expected.items():
                    self.assertCountEqual(seen[key], states, (base, suffix, key))
