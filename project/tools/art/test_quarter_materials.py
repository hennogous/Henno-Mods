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
    def test_bakers_maps_and_shared_building_light(self):
        maps = {"Normal": "CSC_BAKERS_N", "AO": "CSC_BAKERS_AO", "Emissive": "CSC_ALL_E"}
        for stem in maps.values():
            descriptor = bases.xml(MOD / "Textures" / (stem + ".tex"))
            self.assertEqual(bases.text(descriptor), stem)
            self.assertEqual(bases.text(descriptor, ".//m_RelativePath"), stem + ".dds")
            self.assertTrue((MOD / "Textures" / (stem + ".dds")).is_file())
        for name in ("E", "E_2", "NE", "NE_2", "Modern", "Modern_2"):
            material = bases.xml(MOD / "Materials" / f"CSC_BAKERS_{name}.mtl")
            for slot, stem in maps.items():
                if slot == "Emissive" and name.startswith("NE"):
                    continue
                if slot != "Emissive" and name.startswith("Modern"):
                    continue
                self.assertEqual(bases.text(bases.field(material, slot), "m_ObjectName"),
                                 stem, (name, slot))

    def test_tailors_storage_and_crane_use_current_maps(self):
        for name, colour in (("NE", "B"), ("2_NE", "Alt_B")):
            material = bases.xml(MOD / "Materials" / f"CSC_TAILORS_{name}.mtl")
            for slot, suffix in {"BaseColor": colour, "Normal": "N", "AO": "AO",
                                 "Metalness": "M", "Gloss": "G"}.items():
                self.assertEqual(bases.text(bases.field(material, slot), "m_ObjectName"),
                                 "CSC_TAILORS_" + suffix, (name, slot))

    def test_only_worked_ovens_sample_shared_prop_light(self):
        material = bases.xml(MOD / "Materials/CSC_ALL_Props_01.mtl")
        self.assertEqual(bases.text(bases.field(material, "Emissive"), "m_ObjectName"), "CSC_ALL_E")
        lit = []
        # Other prop UV3s can hit bright window pixels on the new sheet.
        for path in (MOD / "Assets").glob("*.ast"):
            if b"CSC_ALL_Props_01" not in path.read_bytes():
                continue
            for model in bases.models(bases.xml(path)):
                for group in model.findall("m_GroupStates/Element"):
                    binding = bases.text(bases.field(group, "Material"), "m_ObjectName")
                    if binding in ("CSC_ALL_Props_01", "CSC_ALL_Props_01_T"):
                        if bases.field(group, "EmissiveEnabled").findtext("m_bValue") == "true":
                            lit.append((path.stem, bases.text(group, "m_MeshName"),
                                        bases.text(group, "m_StateName"), binding))
        self.assertCountEqual(lit, [
            (name, "CSC_Fixed_BAKERS_Oven_v2_01_0", "Worked", "CSC_ALL_Props_01")
            for name in ("CSC_BAKERS_Bakery", "CSC_BAKERS_Bakery_2")
        ])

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
        paths = [MOD / "Textures" / f"CSC_APOTHECARIES_{slot}.dds" for slot in ("B", "N", "G")]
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
