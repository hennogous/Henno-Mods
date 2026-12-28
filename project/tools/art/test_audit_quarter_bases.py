"""Exercise the actual reference Landmarks without writing to the mod."""

import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from window_calibration import DEFAULT_PANTRY

import audit_quarter_bases as bases
from hero_test_assets import asset

MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"


BASE = 'CSC_APOTHECARIES_Herbalist'


class QuarterAuditTests(unittest.TestCase):
    def test_fashion_house_checks_the_moving_shrub_and_its_fixed_neighbours(self):
        base = "CSC_TAILORS_Fashion_House"
        profile = bases.profiles()[base]
        for label in ("Hedge_21", "Hedge_24"):
            with self.subTest(label=label):
                def changed(name):
                    root = asset(name)
                    if name == base + "_2":
                        point = next(p for p in bases.points(root) if bases.text(p) == label)
                        point.find("m_position/x").text = "0"
                    return root

                issues = list(bases.hero_pair_issues(MOD, base, profile, changed, []))
                self.assertTrue(any("changes a standard placement" in i for i in issues))
                self.assertEqual(any("expected one saved pose" in i for i in issues),
                                 label == "Hedge_21")

    def test_decals_never_host_attachment_points(self):
        # The cooker rejects even empty AE placeholders on decal geometry,
        # but MSBuild can still report zero errors. Resolve instance aliases.
        decals = {geo.stem for geo in (MOD / "Geometries").glob("*.geo")
                  if bases.text(bases.xml(geo), "m_ClassName") == "DecalGeometry"}
        self.assertIn("CSC_ALL_Classical_Base_05_Road_Decals", decals)
        for path in (MOD / "Assets").glob("*.ast"):
            root = bases.xml(path)
            owners = {bases.text(m) for m in bases.models(root)
                      if bases.text(m, "m_GeoName") in decals}
            for point in bases.points(root):
                self.assertNotIn(bases.text(point, "m_ModelInstanceName"), owners,
                                 f"{path.stem} / {bases.text(point)}")

    def test_modern_rows_keep_the_matching_service_variant_while_parked(self):
        landmarks = bases.xml(MOD / "ArtDefs/CSC_Landmarks.artdef")
        tilebases = bases.xml(MOD / "XLPs/CSC_Tilebases.xlp")
        entries = {bases.text(e, "m_EntryID") for e in tilebases.findall("m_Entries/Element")}
        self.assertFalse([n for n in entries if "Modern" in n])
        for building in ("Wind Mill", "Water Mill", "Bakery"):
            stem = "CSC_BAKERS_" + building.replace(" ", "_")
            for label, suffix in (("", ""), (" 2", "_2")):
                name = f"06 Modern: {building}{label}"
                rows = [e for e in landmarks.iter("Element") if bases.text(e) == name]
                self.assertEqual([bases.entry(e) for e in rows], [stem + suffix])
                self.assertIn(stem + suffix, entries)
                self.assertNotIn(stem + "_Modern" + suffix, entries)

    def test_fixed_props_keep_their_parent_pivot_and_states(self):
        cart = "CSC_TAILORS_Textile_Workshop_Cart"
        fixtures = [(cart, ["CSC_TAILORS_SailRollStack_Cart"], {"Worked"})]
        for suffix in ("", "_2"):
            fixtures.append(("CSC_BAKERS_Bakery_Modern" + suffix,
                             ["CSC_BAKERS_Hanging_Sign_Modern", "CSC_ALL_Window_Box_Modern"],
                             {"Worked", "Unworked"}))
        for parent, parts, states in fixtures:
            root = asset(parent)
            for part in parts:
                model, = [m for m in bases.models(root) if bases.text(m, "m_GeoName") == part]
                self.assertEqual(bases.visible(model), states)
                self.assertNotIn(part, [bases.entry(p) for p in bases.points(root)])
        self.assertFalse([p for p in bases.points(asset(cart)) if bases.entry(p)])

    def test_wind_mill_wear_survives_route_damage_and_stays_off_water_mill(self):
        for suffix in ("", "_2"):
            store = asset("CSC_BAKERS_Storage_L" + suffix)
            self.assertNotIn("CSC_ALL_Organic_Patch_S", [bases.entry(p) for p in bases.points(store)])
        layouts = []
        for number in ("03", "04", "05", "10", "06", "07", "08", "11"):
            for suffix in (("", "_No_Delivery") if number in ("03", "04", "05") else ("",)):
                root = asset("CSC_BAKERS_Classical_Base_" + number + suffix)
                stores = [bases.entry(p) for p in bases.points(root) if "_Storage_" in bases.entry(p)]
                self.assertEqual(stores, ["CSC_BAKERS_Storage_L" + ("_2" if number in ("10", "11") else "")])
                wear = [p for p in bases.points(root) if bases.text(p).startswith("WindMillWear_")]
                self.assertEqual(len(wear), 4 if number in ("03", "04", "05", "10") else 0)
                if wear:
                    layouts.append(sorted(bases.position(p) for p in wear))
                for p in wear:
                    self.assertEqual(bases.entry(p), "CSC_ALL_Organic_Patch_S")
                    self.assertEqual(bases.text(p, "m_BoneName"), "CSC_ALL_District_Base")
                    self.assertEqual(bases.text(bases.field(p, "TerrainFollowMode"), "m_Value"), "Pivot Height")
        self.assertEqual(layouts, [layouts[0]] * 7)
        self.assertEqual(len(set(layouts[0])), 4)

    def test_workshop_terrace_uses_one_finish_matching_the_appearance(self):
        base = "CSC_TAILORS_Textile_Workshop"
        spec = bases.profiles()[base]
        rack = asset(base + "_SailRack")
        worked = next(g for g in rack.findall(".//m_GroupStates/Element")
                      if bases.text(g, "m_StateName") == "Worked")
        canvas = bases.text(bases.field(worked, "Material"), "m_ObjectName")
        for suffix, active, inactive, material in (
                ("", "TerraceDyes", "TerraceSails", spec["paint"]),
                ("_2", "TerraceSails", "TerraceDyes", canvas)):
            hero = asset(base + suffix)
            rows = {bases.text(g, "m_MeshName"): g for g in hero.findall(".//m_GroupStates/Element")
                    if bases.text(g, "m_StateName") == "Worked"}
            self.assertEqual(list(bases.hero_state_issues(MOD, hero, asset, base, spec)), [])
            surface = bases.field(rows[active], "Material").find("m_ObjectName")
            self.assertEqual(surface.get("text"), material)
            surface.set("text", "WrongPaint")
            bases.field(rows[inactive], "Visible").find("m_bValue").text = "true"
            issues = " ".join(bases.hero_state_issues(MOD, hero, asset, base, spec))
            self.assertIn("unexpected material on " + active, issues)
            self.assertIn("unclassified visible group " + inactive, issues)

    def test_workshop_requires_its_wear_and_both_scaffolds(self):
        base = "CSC_TAILORS_Textile_Workshop"
        spec = bases.profiles()[base]
        # The Pantry Market supplies two frames in one geometry group. Check the
        # complete vertex count and the actual Construction visibility.
        geo = bases.xml(MOD / "Geometries" / (base + "_CON+PIL.geo"))
        frame = next(g for g in geo.findall("m_Meshes/Element") if bases.text(g) == "Scaffolding")
        self.assertEqual(frame.findtext("m_nVertexCount"), "588")
        for suffix in ("", "_2"):
            hero = asset(base + suffix)
            self.assertEqual(list(bases.hero_state_issues(MOD, hero, asset, base, spec)), [])
            group = next(g for g in hero.findall(".//m_GroupStates/Element")
                         if bases.text(g, "m_MeshName") == "Scaffolding"
                         and bases.text(g, "m_StateName") == "Construction")
            bases.field(group, "Visible").find("m_bValue").text = "false"
            issues = list(bases.hero_state_issues(MOD, hero, asset, base, spec))
            self.assertTrue(any("Scaffolding visible" in msg for msg in issues), issues)
        for name in ("CSC_ALL_Organic_Patch_L", "CSC_ALL_Barrel_Classical_Worked",
                     base + "_SailRack"):
            hero = asset(base + "_2")
            self.assertEqual(list(bases.hero_state_issues(MOD, hero, asset, base, spec)), [])
            p = next(p for p in bases.points(hero) if bases.entry(p) == name)
            p.find(".//m_EntryName").set("text", "DIS_COM_Crate")
            issues = list(bases.hero_state_issues(MOD, hero, asset, base, spec))
            self.assertTrue(any("occupation props" in msg for msg in issues), issues)

    def test_herbalist_yard_is_exclusive_to_each_state(self):
        spec = bases.profiles()[BASE]
        for suffix in ("", "_2"):
            hero = asset(BASE + suffix)
            self.assertEqual(list(bases.hero_state_issues(MOD, hero, asset, BASE, spec)), [])
            for model in bases.models(hero):
                for group in model.findall("m_GroupStates/Element"):
                    mesh = bases.text(group, "m_MeshName")
                    state = bases.text(group, "m_StateName")
                    if (mesh, state) in {("YardStock", "Worked"), ("RackBreakage", "Construction")}:
                        bases.field(group, "Visible").find("m_bValue").text = "true"
            issues = list(bases.hero_state_issues(MOD, hero, asset, BASE, spec))
            for name in ("YardStock", "RackBreakage"):
                self.assertTrue(any(f"{name} visible" in msg for msg in issues), issues)

    def test_finished_hero_rejects_wrong_paint_and_wrong_size(self):
        spec = bases.profiles()[BASE]
        self.assertTrue(spec["quarter_atlas"])
        self.assertEqual(spec["atlas_rect"], [0, 0, 0.5, 0.5])
        info = bases.texture_info

        def swapped(mod, tex):
            if tex == "CSC_APOTHECARIES_Alt_B":
                return "CSC_APOTHECARIES_B (1024x1024)"
            if tex == "CSC_APOTHECARIES_G":
                return tex + " (512x512)"
            return info(mod, tex)

        with patch.object(bases, "texture_info", swapped):
            issues = list(bases.hero_state_issues(MOD, asset(BASE + "_2"), asset, BASE, spec))
        self.assertEqual(len(issues), 2, issues)
        self.assertTrue(any("BaseColor requires CSC_APOTHECARIES_Alt_B" in i for i in issues))
        self.assertTrue(any("Gloss requires CSC_APOTHECARIES_G" in i for i in issues))

    def test_only_the_pillaged_herbalist_shell_burns(self):
        for suffix in ("", "_2"):
            hero = asset("CSC_APOTHECARIES_Herbalist" + suffix)
            for model in bases.models(hero):
                for group in model.findall("m_GroupStates/Element"):
                    mesh = bases.text(group, "m_MeshName")
                    state = bases.text(group, "m_StateName")
                    if mesh.endswith("_Shell") or mesh == "Scaffolding":
                        burn = bases.field(group, "BurnMaterial").find("m_ObjectName")
                        if state == "Construction":
                            burn.set("text", "DefaultBurnMaterial")
                        elif state == "Pillaged":
                            burn.set("text", "")
            issues = list(bases.hero_state_issues(MOD, hero, asset, BASE, bases.profiles()[BASE]))
            self.assertEqual(len(issues), 3, issues)
            for label in ("_Shell in Construction", "Scaffolding in Construction", "_Shell in Pillaged"):
                self.assertTrue(any("BurnMaterial" in i and label in i for i in issues), issues)

    def test_herbalist_states_follow_the_hero_and_its_table(self):
        for suffix in ("", "_2"):
            hero = asset("CSC_APOTHECARIES_Herbalist" + suffix)
            self.assertEqual(list(bases.hero_state_issues(MOD, hero, asset, BASE, bases.profiles()[BASE])), [])
            for model in bases.models(hero):
                for group in model.findall("m_GroupStates/Element"):
                    if bases.text(group, "m_StateName") == "Pillaged":
                        if bases.text(group, "m_MeshName") == "Scaffolding":
                            bases.field(group, "Visible").find("m_bValue").text = "true"
                        elif bases.text(group, "m_MeshName").endswith("_Shell"):
                            bases.field(group, "EmissiveEnabled").find("m_bValue").text = "true"
            for p in bases.points(hero):
                if bases.text(p) == "Debris_Awning":
                    p.find("m_scale").text = "0"
                if bases.text(p) == "Debris_FrontRoof":
                    p.find("m_scale").text = "0.91"
            issues = list(bases.hero_state_issues(MOD, hero, asset, BASE, bases.profiles()[BASE]))
            for label in ("Scaffolding", "emission setting", "Debris_Awning", "reference roof range"):
                self.assertTrue(any(label in issue for issue in issues), issues)

    def test_medium_store_needs_more_goods_on_the_correct_model(self):
        read = bases.xml

        def changed(path):
            root = read(path)
            if path.name == "CSC_APOTHECARIES_Storage_M.ast":
                stock = [p for p in bases.points(root) if bases.text(p).startswith("Stock_")]
                stock[0].find("m_Name").set("text", "Stock_Test")
                stock[0].find("m_ModelInstanceName").set("text", "CSC_Storage_S")
                bases.field(stock[0], "Cull Mode").find("m_Value").set("text", "PERMANENT")
                for p in stock[1:]:
                    p.find("m_Name").set("text", "Unclassified")
            return root

        _, baseline = bases.audit(MOD, bases.APOTH)
        self.assertFalse(any("Storage_M" in issue for issue in baseline), baseline)
        with patch.object(bases, "xml", changed):
            _, issues = bases.audit(MOD, bases.APOTH)
        for expected in ("needs more stock", "Stock_Test anchor", "Stock_Test cull"):
            self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_herbalist_opening_preserves_the_other_yards(self):
        before, after = [
            bases.xml(MOD / "Assets" / f"CSC_APOTHECARIES_Ancient_Base_{suffix}.ast")
            for suffix in ("01", "02")
        ]
        self.assertEqual(list(bases.herbalist_opening_issues(before, after)), [])
        for label, field in (("East_18", "m_position/z"), ("newAttachmentPoint_34", "m_orientation/z")):
            value = next(p for p in bases.points(after) if bases.text(p) == label).find(field)
            saved = value.text
            value.text = "0.000000"
            self.assertTrue(any(label in issue for issue in bases.herbalist_opening_issues(before, after)))
            value.text = saved
        placements = after.find("m_BehaviorData/m_behaviorDataSets/m_attachmentPoints/m_Points")
        for name in ("East_08", "Garden_Fork_Pine_6", "Construction_Campus"):
            placements.append(next(p for p in bases.points(before) if bases.text(p) == name))
        next(p for p in placements if bases.text(p) == "West_07").find("m_scale").text = "0.01"
        after.find("m_GeometrySet/m_ModelInstances").append(
            next(m for m in bases.models(before) if bases.text(m).endswith("_CON_Decals"))
        )
        issues = list(bases.herbalist_opening_issues(before, after))
        for expected in ("East_08", "Garden_Fork_Pine_6", "West_07",
                         "construction attachments", "construction geometry"):
            self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_donor_tint_and_construction_debris(self):
        read = bases.xml

        def changed(path):
            root = read(path)
            if path.name == "CSC_Landmarks.artdef":
                for d in root.findall("m_RootCollections/Element/Element"):
                    if bases.text(d) == "DISTRICT_CSC_APOTHECARIES_QUARTER":
                        tint = bases.field(d.find("m_Fields"), "TintColor")
                        for k, v in zip("rgb", ("165", "73", "161")):
                            tint.find("m_" + k).text = v
            elif path.name == "CSC_ALL_PLNT_ANC_Bld_B.ast":
                for model in bases.models(root):
                    for group in model.findall("m_GroupStates/Element"):
                        if bases.text(group, "m_StateName") == "Construction":
                            bases.field(group, "Visible").find("m_bValue").text = "true"
            return root

        with patch.object(bases, "xml", changed):
            _, issues = bases.audit(MOD, bases.APOTH, ancient_only=True)
        self.assertTrue(any("TintColor" in issue for issue in issues))
        self.assertEqual(sum("visible during construction" in i for i in issues), 2)

    def test_well_tree_and_rural_walls(self):
        for suffix in ("01", "02"):
            ast = bases.xml(
                MOD / "Assets" / f"CSC_APOTHECARIES_Ancient_Base_{suffix}.ast"
            )
            self.assertEqual(list(bases.ancient_yard_issues(ast)), [])
            for point in bases.points(ast):
                if bases.entry(point) == bases.SHADE_TREE:
                    point.find("m_position/x").text = "20"
                if bases.entry(point).startswith("IMP_PLNT_ANC_Wall_Rock"):
                    bases.field(point, "Asset").find("m_EntryName").set(
                        "text", "CSC_ALL_Garden_Wall_Curve"
                    )
            self.assertEqual(len(list(bases.ancient_yard_issues(ast))), 1)
            self.assertEqual(len(list(bases.apothecaries_tree_issues(ast))), 1)

    def test_preview_citrus_cannot_replace_the_shade_trees(self):
        ast = bases.xml(MOD / "Assets/CSC_APOTHECARIES_Ancient_Base_01.ast")
        for point in bases.points(ast):
            if bases.entry(point) == bases.SHADE_TREE:
                bases.field(point, "Asset").find("m_EntryName").set(
                    "text", "RES_Citrus_Tree_Bld_A"
                )
        problems = list(bases.apothecaries_tree_issues(ast))
        self.assertTrue(any("well court" in message for message in problems))

    def test_well_tree_material_is_checked(self):
        read = bases.xml

        def changed(path):
            root = read(path)
            if path.name == "CSC_ALL_Forest_Decid_02.ast":
                bases.field(root, "Material").find("m_ObjectName").set("text", "Trees_Pine")
            return root

        with patch.object(bases, "xml", changed):
            _, issues = bases.audit(MOD, bases.APOTH, ancient_only=True)
        self.assertTrue(any("Forest_Decid_02 material" in issue for issue in issues))

    def test_district_trees_across_saved_bases_including_preview(self):
        for path in (MOD / "Assets").glob("CSC_APOTHECARIES_*_Base_*.ast"):
            with self.subTest(base=path.stem):
                ast = bases.xml(path)
                self.assertEqual(list(bases.apothecaries_tree_issues(ast)), [])
        ast = bases.xml(MOD / "Assets/CSC_APOTHECARIES_Ancient_Base_01.ast")
        trees = [p for p in bases.points(ast) if bases.entry(p) == "Tree_B_Lg"]
        self.assertTrue(any(
            abs(float(p.findtext("m_position/x")) + 8.5) < 2
            and abs(float(p.findtext("m_position/y")) + 11.1) < 2
            for p in trees
        ))
        for bad in ("Tree_Decid_03", "CSC_ALL_Forest_Pine_02", bases.SHADE_TREE):
            with self.subTest(replacement=bad):
                bases.field(trees[0], "Asset").find("m_EntryName").set("text", bad)
                self.assertTrue(list(bases.apothecaries_tree_issues(ast)))
        bases.field(trees[0], "Asset").find("m_EntryName").set("text", "Tree_B_Lg")
        bases.field(trees[1], "Asset").find("m_BLPPackage").set(
            "text", "landmarks/csc_tilebases"
        )
        issues = list(bases.apothecaries_tree_issues(ast))
        self.assertTrue(any("landmarks/tilebases" in issue for issue in issues))

    def test_texture_header_dimensions_and_empty_slot(self):
        with TemporaryDirectory() as directory:
            mod = Path(directory)
            (mod / "Textures").mkdir()
            path = mod / "Textures/roof.dds"
            path.write_bytes(struct.pack("<4sIIII", b"DDS ", 124, 0, 256, 512))
            self.assertEqual(bases.texture_info(mod, "roof"), "roof (512x256)")
            self.assertEqual(bases.texture_info(mod, ""), "unbound")
            path.write_bytes(b"DDS ")
            self.assertIn("invalid", bases.texture_info(mod, "roof"))

    def test_reference_selections(self):
        for quarter, count in (("BAKERS", 17), ("TAILORS", 10)):
            with self.subTest(quarter=quarter):
                rows, issues = bases.audit(MOD, quarter, DEFAULT_PANTRY)
                self.assertEqual(issues, [])
                self.assertEqual(len(rows), count)

    def test_well_and_fountain_follow_the_fourth_stage(self):
        for road, base in (("03", "03"), ("04", "04"), ("05", "06")):
            name = "CSC_TAILORS_Classical_Base_" + base
            ast = bases.xml(MOD / "Assets" / (name + ".ast"))
            self.assertFalse(bases.centre_issues(name, ast, road))
            self.assertTrue(
                bases.centre_issues(name, ast, "01" if road != "03" else "04")
            )

    def test_quarter_fountain_and_paving_match(self):
        for quarter, stem in bases.COURTS.items():
            name = f"CSC_{quarter}_Classical_Base_05"
            with self.subTest(name=name):
                ast = bases.xml(MOD / "Assets" / (name + ".ast"))
                self.assertFalse(bases.centre_issues(name, ast, "05"))
                point = next(p for p in bases.points(ast) if bases.entry(p) == stem + "_Fountain")
                asset = bases.field(point, "Asset").find("m_EntryName")
                asset.set("text", "Fountain_Round_Lg")
                self.assertTrue(bases.centre_issues(name, ast, "05"))
                asset.set("text", stem + "_Fountain")
                court = next(m for m in bases.models(ast) if bases.text(m) == stem + "_Court")
                bases.field(court, "Material").find("m_ObjectName").set("text", "old")
                self.assertIn("shared CSC_ALL_Court", bases.centre_issues(name, ast, "05")[0])

    def test_centre_follows_occupants_across_mills_and_storage_variants(self):
        for quarter, incomplete, complete in (
            ("BAKERS", (4, 7), (5, 8, 10, 11)),
            ("TAILORS", (4,), (5, 6)),
            ("APOTHECARIES", (4,), (5, 6)),
        ):
            stem = bases.COURTS[quarter]
            for number in incomplete + complete:
                name = f"CSC_{quarter}_Classical_Base_{number:02}"
                with self.subTest(name=name):
                    ast = bases.xml(MOD / "Assets" / (name + ".ast"))
                    road = "05" if number in complete else "04"
                    self.assertEqual([], bases.centre_issues(name, ast, road))
                    other = "04" if road == "05" else "05"
                    self.assertTrue(bases.centre_issues(name, ast, other))
                    fountain = next(bases.entry(p) for p in bases.points(ast)
                                    if bases.entry(p).endswith("_Fountain"))
                    water = bases.xml(MOD / "Assets" / (fountain + ".ast"))
                    expected = ["CSC_ALL_Fountain"]
                    if number in complete:
                        expected.append(stem + "_Statue")
                    self.assertCountEqual(expected, [bases.text(g, "m_GeoName")
                                                     for g in bases.models(water)])

    def test_apothecaries_six_preserves_the_full_base_and_flips_only_the_store(self):
        prefix = "CSC_APOTHECARIES_"
        def load(stem):
            return bases.xml(MOD / "Assets" / (prefix + stem + ".ast"))

        def layout(ast):
            return [(bases.text(p), bases.entry(p), bases.position(p),
                     tuple(p.findtext("m_orientation/" + axis) for axis in "xyz"),
                     p.findtext("m_scale")) for p in bases.points(ast)]

        standard = load("Classical_Base_05")
        active = load("Classical_Base_06")
        self.assertEqual(layout(active), [
            (name, ref + "_2" if ref == prefix + "Storage_L" else ref, *pose)
            for name, ref, *pose in layout(standard)
        ])
        store = load("Storage_L_2")
        self.assertEqual(layout(load("Storage_L")), layout(store))
        for model in bases.models(store):
            for group in model.findall("m_GroupStates/Element"):
                mat = bases.text(bases.field(group, "Material"), "m_ObjectName")
                if bases.text(group, "m_StateName") == "Worked" and bases.text(model) == "CSC_Storage_L":
                    self.assertEqual(mat, prefix + "2_NE")
                if bases.text(model) == "CSC_Storage_L_CON+PIL":
                    self.assertNotEqual(mat, prefix + "2_NE")
        paint = bases.xml(MOD / "Materials" / (prefix + "2_NE.mtl"))
        self.assertEqual(bases.text(bases.field(paint, "BaseColor"), "m_ObjectName"),
                         "CSC_APOTHECARIES_Alt_B")

    def test_guide_may_not_be_packaged(self):
        read = bases.xml

        def changed(path):
            root = read(path)
            if path.name == "CSC_Tilebases.xlp":
                root.find("m_Entries/Element/m_ObjectName").set("text", "Hex")
            return root

        with patch.object(bases, "xml", changed):
            _, issues = bases.audit(MOD, "TAILORS", ancient_only=True)
        self.assertIn("Reference hex in exported XLP", issues)

    def test_misplaced_road_and_incomplete_service_rule(self):
        read = bases.xml

        def changed(path):
            root = read(path)
            if path.name == "CSC_TAILORS_Classical_Base_04.ast":
                for geo in root.iter("m_GeoName"):
                    if geo.get("text", "").endswith("_Road_Decals"):
                        geo.set("text", "CSC_ALL_Classical_Base_03_Road_Decals")
            elif path.name == "CSC_Landmarks.artdef":
                for value in root.iter("m_Value"):
                    rule = value.get("text", "")
                    if "TAILORS_STAGE_4" in rule and " and " in rule:
                        value.set("text", rule.replace(" and ", " or ", 1))
            return root

        with patch.object(bases, "xml", changed):
            _, issues = bases.audit(MOD, "TAILORS", DEFAULT_PANTRY)
        self.assertEqual(len(issues), 2)
        self.assertTrue(any("04 roads" in issue for issue in issues))
        self.assertTrue(any("06 check all three" in issue for issue in issues))

    def test_two_independent_upper_buildings(self):
        rows = dict(bases.expected_rows(bases.APOTH))
        self.assertEqual(len(rows), 8)
        self.assertEqual(
            rows[bases.DEFAULT, ("ALCHEMIST", "HERBALIST"), False], ("04", "L", True)
        )
        self.assertEqual(
            rows[bases.DEFAULT, ("APOTHECARY", "HERBALIST"), False], ("03", "L", True)
        )
        self.assertEqual(
            rows[bases.ANCIENT, ("HERBALIST",), False], ("Ancient", "S", False)
        )


if __name__ == "__main__":
    unittest.main()
