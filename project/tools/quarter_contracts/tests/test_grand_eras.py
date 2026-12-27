"""Grand Eras contract. Exercise actual action order and a CSC gameplay snapshot."""
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks.design_text import effective_text, text_actions
from quarter_checks.tailors_assertions import _runtime_database


class GrandErasTests(unittest.TestCase):
    def test_conditional_actions(self):
        manifest = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8"))
        actions = {a["id"]: a for a in manifest["blocks"]["inGameActions"]}
        for suffix, kind in [("", "UpdateDatabase"), ("_TEXT", "UpdateText")]:
            name = "ModSupport_6T" + suffix
            action = actions[name]
            self.assertEqual(action["type"], kind)
            self.assertEqual(action["criteria"], ["ModSupport_6T"])
            self.assertEqual(action["files"], ["ModSupport/" + name + ".sql"])
            self.assertGreater(int(action["properties"]["LoadOrder"]), 15000)

    def test_localized_service_names(self):
        actions = text_actions(ROOT)
        for ge, garden, mc in product((False, True), repeat=3):
            enabled = {k for k, on in zip(("ModSupport_6T", "ModSupport_LGD", "Monopolies_Mode"),
                                           (ge, garden, mc)) if on}
            with self.subTest(enabled=enabled):
                rows = effective_text(actions, enabled)
                cafe = "LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION" + ("_GARDEN" if garden else "")
                self.assertEqual("Industry" in rows[cafe], mc)
                self.assertEqual("Conservatory" in rows[cafe], garden)
                self.assertEqual("LOC_CSC_6T_SPINNING_WHEEL_TRIGGER" in rows, ge)
                for tag, old, new in [
                    (cafe, "Urbanization", "Conservation"),
                    ("LOC_BUILDING_CSC_TAILORS_TAILOR_DESCRIPTION", "Divine Right", "Patronage"),
                    ("LOC_BUILDING_CSC_APOTHECARIES_HERBALIST_DESCRIPTION", "Mysticism", "Consecration"),
                    ("LOC_BUILDING_CSC_APOTHECARIES_APOTHECARY_DESCRIPTION", "Gunpowder", "Metal Casting"),
                    ("LOC_BUILDING_CSC_APOTHECARIES_ALCHEMIST_DESCRIPTION", "Chemistry", "Medicine"),
                ]:
                    self.assertIn("At " + (new if ge else old), rows[tag])
                    for key, text in rows.items():
                        if "CSC" in key:
                            self.assertNotIn("At " + (old if ge else new) + ",", text, key)
                            self.assertNotIn("at " + (old if ge else new) + ".", text, key)
                if garden:
                    self.assertIn("At " + ("Conservation" if ge else "Urbanization"),
                                  rows["LOC_CSC_BAKERS_STAGE_4_EFFECT_GARDEN"])

    def test_gameplay_patch(self):
        # Use the actual compiled Service requirements and Dockmaster templates.
        # Only the two 6T extension table interfaces are needed from the Workshop.
        path = _runtime_database()
        if not path.is_file():
            self.skipTest("Set CSC_GAMEPLAY_DATABASE to a CSC gameplay snapshot")
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        source = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        self.addCleanup(source.close)
        source.backup(db)
        if not db.execute("SELECT 1 FROM Buildings WHERE BuildingType='BUILDING_CSC_APOTHECARIES_HERBALIST'").fetchone():
            self.skipTest("Snapshot lacks the three active CSC Quarters")
        db.executescript("""
            PRAGMA foreign_keys=OFF;
            CREATE TABLE IF NOT EXISTS CivicSpecialUnlockables
                (Unlockable PRIMARY KEY, PrereqCivic, Description, Background, Icon, Civilopedia);
            CREATE TABLE IF NOT EXISTS TechSpecialUnlockables
                (Unlockable PRIMARY KEY, PrereqTech, Description, Background, Icon, Civilopedia);
            DELETE FROM CivicSpecialUnlockables WHERE Unlockable GLOB 'BUILDING_CSC_*';
            DELETE FROM TechSpecialUnlockables WHERE Unlockable GLOB 'BUILDING_CSC_*';
            DELETE FROM Boosts WHERE TechnologyType='TECH_6T_SPINNING_WHEEL';
            DELETE FROM BuildingModifiers WHERE ModifierId GLOB 'MOD_CSC_TAILORS_*DOCKMASTER*6T_POST_CLASSICAL_*';
            DELETE FROM ModifierArguments WHERE ModifierId GLOB 'MOD_CSC_TAILORS_*DOCKMASTER*6T_POST_CLASSICAL_*';
            DELETE FROM Modifiers WHERE ModifierId GLOB 'MOD_CSC_TAILORS_*DOCKMASTER*6T_POST_CLASSICAL_*';
        """)
        db.executescript((ROOT / "Civ Supply Chains/ModSupport/ModSupport_6T.sql").read_text(encoding="utf-8-sig"))
        for name, tech, civic in [
            ("BAKERS_BAKERY", None, "CIVIC_6T_MERCHANT_LEAGUES"),
            ("TAILORS_TAILOR", None, "CIVIC_6T_ESTATES"),
            ("APOTHECARIES_HERBALIST", "TECH_6T_CALENDAR", None),
            ("APOTHECARIES_APOTHECARY", "TECH_6T_ALCHEMY", None),
            ("APOTHECARIES_ALCHEMIST", "TECH_PRINTING", None),
        ]:
            self.assertEqual(db.execute("SELECT PrereqTech,PrereqCivic FROM Buildings WHERE BuildingType=?",
                                        ("BUILDING_CSC_" + name,)).fetchall(), [(tech, civic)])
        for requirement, node, count in [
            ("STAGE_4_EFFECT_TECH_OR_CIVIC", "CIVIC_CONSERVATION", 2 + db.execute(
                "SELECT COUNT(*) FROM Buildings WHERE BuildingType='BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN'"
            ).fetchone()[0]),
            ("TAILORS_PLAYER_HAS_DIVINE_RIGHT", "CIVIC_6T_PATRONAGE", 1),
            ("APOTHECARIES_PLAYER_HAS_MYSTICISM", "CIVIC_6T_CONSECRATION", 1),
            ("APOTHECARIES_PLAYER_HAS_GUNPOWDER", "TECH_METAL_CASTING", 1),
            ("APOTHECARIES_PLAYER_HAS_CHEMISTRY", "TECH_6T_MEDICINE", 1),
        ]:
            self.assertEqual(db.execute("SELECT Value FROM RequirementArguments WHERE RequirementId=?",
                                        ("REQ_CSC_" + requirement,)).fetchall(), [(node,)])
            tree = "Civic" if node.startswith("CIVIC") else "Tech"
            self.assertEqual(db.execute(f"""
                SELECT COUNT(*) FROM {tree}SpecialUnlockables s JOIN Buildings b ON b.BuildingType=s.Icon
                WHERE s.Prereq{tree}=? AND s.Icon GLOB 'BUILDING_CSC_*' AND s.Description=b.Description
            """, (node,)).fetchone()[0], count)
        self.assertEqual(db.execute("""
            SELECT BuildingType,NumItems,Boost FROM Boosts WHERE TechnologyType='TECH_6T_SPINNING_WHEEL'
        """).fetchall(), [("BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP", 2, 40)])
        classes = db.execute("""
            SELECT p.Value FROM BuildingModifiers b JOIN ModifierArguments a USING(ModifierId)
            JOIN ModifierArguments e ON e.ModifierId=a.Value AND e.Name='EraType'
            JOIN ModifierArguments p ON p.ModifierId=a.Value AND p.Name='UnitPromotionClass'
            JOIN ModifierArguments m ON m.ModifierId=a.Value AND m.Name='Amount'
            WHERE b.BuildingType='BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP' AND a.Name='ModifierId'
              AND e.Value='ERA_6T_POST_CLASSICAL' AND m.Value='20'
        """).fetchall()
        self.assertCountEqual(classes, [("PROMOTION_CLASS_NAVAL_" + k,) for k in ("MELEE", "RANGED", "RAIDER")])
