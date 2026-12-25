"""Verify runtime material bindings independently of the original FGX group IDs."""
from pathlib import Path
import unittest

import audit_quarter_bases as bases
import audit_texture_changes as textures
from hero_test_assets import asset


MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
PREFIX = "CSC_APOTHECARIES_"
BARREL = "CSC_ALL_Barrel_Classical_Worked"


class QuarterMaterials(unittest.TestCase):
    def test_quarter_surfaces_and_delivery(self):
        names = {PREFIX + suffix for suffix in ("E", "2_E", "NE", "2_NE")}
        files = (MOD / "Materials").glob(PREFIX + "*.mtl")
        self.assertEqual({p.stem for p in files if bases.text(bases.xml(p), "m_ClassName") == "Landmark"}, names)
        for path in (MOD / "Assets").glob(PREFIX + "*.ast"):
            for model in bases.models(bases.xml(path)):
                for group in model.findall("m_GroupStates/Element"):
                    binding = bases.text(bases.field(group, "Material"), "m_ObjectName")
                    if binding.startswith(PREFIX) and not binding.endswith("_Cobbles"):
                        self.assertIn(binding, names, path.name)
                        if binding.endswith("_E"):
                            self.assertEqual(bases.text(group, "m_StateName"), "Worked")
        for key in (PREFIX + "Delivery", PREFIX + "Herbalist_HerbBox", "CSC_ALL_Delivery_Donkey"):
            for model in bases.models(asset(key)):
                self.assertEqual(bases.visible(model), {"Worked"}, key)

    def test_hero_texture_checks_visit_all_three_cells(self):
        paths = [MOD / "Textures" / f"CSC_Atlas_{slot}_APOTHECARIES.dds" for slot in ("B", "N", "G")]
        checks = list(textures.surfaces(paths, bases.profiles(), MOD / "Materials", {}))
        for path in paths:
            self.assertEqual({rect for source, _, _, rect in checks if source == path and rect[2] - rect[0] == .5},
                             {(0, 0, .5, .5), (.5, 0, 1, .5), (0, .5, .5, 1)})

    def test_one_worked_barrel_and_no_native_barrel_attachments(self):
        model, = bases.models(asset(BARREL))
        self.assertEqual(bases.text(model, "m_GeoName"), BARREL)
        self.assertEqual(bases.visible(model), {"Worked"})
        for group in model.findall("m_GroupStates/Element"):
            self.assertEqual(bases.text(bases.field(group, "Material"), "m_ObjectName"), "CSC_ALL_Props_01")
        rows = bases.xml(MOD / "XLPs/CSC_Tilebases.xlp").findall("m_Entries/Element")
        names = [bases.text(row, "m_ObjectName") for row in rows]
        self.assertEqual(names.count(BARREL), 1)
        for name in names:
            if not name.startswith(("CSC_BAKERS_", "CSC_TAILORS_", PREFIX)):
                continue
            for point in bases.points(asset(name)):
                ref = bases.entry(point)
                self.assertNotIn(ref, ("DIS_PRD_Barrel", "PROP_Barrel_Classical"), name)
                if ref == BARREL:
                    binding = bases.field(point, "Asset")
                    self.assertEqual(bases.text(binding, "m_BLPPackage").lower(), "landmarks/csc_tilebases")
                    self.assertEqual(bases.text(binding, "m_XLPPath").lower(), "csc_tilebases.xlp")
