"""Grand Eras contract. Exercise actual action order and a CSC gameplay snapshot."""
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks.design_text import effective_text, text_actions
from quarter_checks.tailors_assertions import _runtime_database


class GrandErasTests(unittest.TestCase):
    def test_conditional_actions(self):
        manifest = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8"))
        actions = {a["id"]: a for a in manifest["blocks"]["inGameActions"]}
        # Civ can load Data/ before Lua_UI/ within a single action. On a
        # fresh game the cards must read completed rules before compilation.
        cards = actions["CSC_AdjacencyPolicies"]
        self.assertEqual(cards["files"], ["Data/CSC_Policies.sql"])
        self.assertEqual(cards["type"], "UpdateDatabase")
        self.assertLess(int(actions["CSC_AdjacencyProcessor"]["properties"]["LoadOrder"]), int(cards["properties"]["LoadOrder"]))
        self.assertLess(int(cards["properties"]["LoadOrder"]), int(actions["CSC_AdjacencyModifiers"]["properties"]["LoadOrder"]))
        self.assertLess(int(cards["properties"]["LoadOrder"]), int(actions["ModSupport_6T"]["properties"]["LoadOrder"]))
        for suffix, kind in [("", "UpdateDatabase"), ("_TEXT", "UpdateText")]:
            name = "ModSupport_6T" + suffix
            action = actions[name]
            self.assertEqual(action["type"], kind)
            self.assertEqual(action["criteria"], ["ModSupport_6T"])
            self.assertEqual(action["files"], ["ModSupport/" + name + ".sql"])
            self.assertGreater(int(action["properties"]["LoadOrder"]), 15000)

        criteria = {c["attributes"]["id"]: c["children"] for c in manifest["blocks"]["actionCriteria"]}
        self.assertEqual(criteria["NoGrandEras"], [
            dict(criteria["ModSupport_6T"][0], attributes={"inverse": "1"})
        ])
        for name in ("CSC_Eurekas", "CSC_EngineeringEureka"):
            self.assertEqual(actions[name]["criteria"], ["NoGrandEras"])
        self.assertGreater(int(actions["CSC_Eurekas"]["properties"]["LoadOrder"]),
                           int(actions["CSC_Q_ALL_Definitions"]["properties"]["LoadOrder"]))

    def test_base_eurekas(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE Boosts (TechnologyType, Boost, BoostClass, BuildingType, NumItems DEFAULT 0,
                                 TriggerDescription, TriggerLongDescription);
            INSERT INTO Boosts VALUES
                ('TECH_ENGINEERING', 50, 'BOOST_TRIGGER_CONSTRUCT_BUILDING', 'BUILDING_WALLS', 0, 'old', 'old'),
                ('TECH_APPRENTICESHIP', 40, 'BOOST_TRIGGER_HAVE_X_IMPROVEMENTS', NULL, 3, 'mines', 'mines');
        """)
        patch = (ROOT / "Civ Supply Chains/Data/CSC_Eurekas.sql").read_text(encoding="utf-8-sig")
        db.executescript(patch)
        rows = effective_text(text_actions(ROOT), set())
        self.assertEqual(db.execute("""
            SELECT TechnologyType, Boost, BoostClass, BuildingType, NumItems FROM Boosts ORDER BY TechnologyType
        """).fetchall(), [
            ("TECH_APPRENTICESHIP", 40, "BOOST_TRIGGER_HAVE_X_IMPROVEMENTS", None, 3),
            ("TECH_CONSTRUCTION", 40, "BOOST_TRIGGER_CONSTRUCT_BUILDING", "BUILDING_WALLS", 0),
            ("TECH_ENGINEERING", 50, "BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH", None, 2),
        ])
        for tech, objective in [("CONSTRUCTION", "Build Ancient Walls."), ("ENGINEERING", "Build 2 Quarters.")]:
            trigger, story = db.execute("SELECT TriggerDescription, TriggerLongDescription FROM Boosts "
                                        "WHERE TechnologyType=?", ("TECH_" + tech,)).fetchone()
            self.assertEqual(rows[trigger], objective)
            self.assertTrue(rows[story])

        # A third party may supply either objective before CSC runs.
        db.execute("UPDATE Boosts SET BoostClass='other', TriggerDescription='custom'")
        db.executescript(patch)
        self.assertEqual(db.execute("SELECT TriggerDescription FROM Boosts").fetchall(), [("custom",)] * 3)

    def test_engineering_counts_completed_sites(self):
        from lupa import LuaRuntime
        script = (ROOT / "Civ Supply Chains/Lua_UI/CSC_EngineeringEureka.lua").read_text(encoding="utf-8-sig")
        lua = LuaRuntime()
        lua.execute("""
            local function rows(list)
                return function()
                    local i = 0
                    return function() i = i + 1 return list[i] end
                end
            end
            boost = {TechnologyType='TECH_ENGINEERING', TriggerDescription='mines', NumItems=2}
            GameInfo = {
                Technologies={TECH_ENGINEERING={Index=42}}, Boosts=rows({boost}),
                Districts=rows({{Index=1, DistrictType='DISTRICT_CSC_BAKERS_QUARTER'},
                                {Index=2, DistrictType='DISTRICT_CAMPUS'}})
            }
            Events = {DistrictBuildProgressChanged={Add=function(f) progress=f end}}
            function site(kind, done)
                return {GetType=function() return kind end, IsComplete=function() return done end}
            end
            function city(list)
                return {GetDistricts=function() return {
                    GetNumDistricts=function() return #list end,
                    GetDistrictByIndex=function(_, i) return list[i+1] end} end}
            end
            second = {site(1, false)}
            cities = {city({site(1, true), site(2, true)}), city(second)}
            grants = 0
            local techs = {
                HasTech=function() return researched end,
                HasBoostBeenTriggered=function() return grants > 0 end,
                TriggerBoost=function(_, index, source) assert(index == 42 and source == 0) grants = grants + 1 end
            }
            Players = {[0]={GetTechs=function() return techs end,
                            GetCities=function() return {Members=function() return ipairs(cities) end} end}}
            function tick() progress(0, 3, 2, 1, 1, 1, 0, 0, 100) end
        """)
        lua.execute(script)
        self.assertIsNone(lua.globals().progress)
        lua.execute("boost.TriggerDescription='LOC_CSC_ENGINEERING_TRIGGER'")
        lua.execute(script)
        lua.execute("tick() tick()")
        self.assertEqual(lua.globals().grants, 0)
        lua.execute("second[1]=site(1,true) researched=true tick()")
        self.assertEqual(lua.globals().grants, 0)
        lua.execute("researched=false tick() tick()")
        self.assertEqual(lua.globals().grants, 1)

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
                chapter = "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_APOTHECARIES_{}_CHAPTER_CSCHAIN_PARA_1"
                for building, node in [("Apothecary", "Monasticism"), ("Alchemist", "Alchemy")]:
                    unlock = f"{node} unlocks the {building}"
                    self.assertEqual(unlock in rows[chapter.format("HERBALIST")], ge)
                    self.assertEqual(unlock in rows[chapter.format(building.upper())], ge)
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
            DELETE FROM BuildingModifiers WHERE ModifierId='MOD_CSC_BOOST_6T_ALCHEMY';
            DELETE FROM ModifierArguments WHERE ModifierId='MOD_CSC_BOOST_6T_ALCHEMY';
            DELETE FROM Modifiers WHERE ModifierId='MOD_CSC_BOOST_6T_ALCHEMY';
            DELETE FROM BuildingModifiers WHERE ModifierId GLOB 'MOD_CSC_TAILORS_*DOCKMASTER*6T_POST_CLASSICAL_*';
            DELETE FROM ModifierArguments WHERE ModifierId GLOB 'MOD_CSC_TAILORS_*DOCKMASTER*6T_POST_CLASSICAL_*';
            DELETE FROM Modifiers WHERE ModifierId GLOB 'MOD_CSC_TAILORS_*DOCKMASTER*6T_POST_CLASSICAL_*';
        """)
        # Replay the base cards even when this snapshot already contains 6T.
        db.create_function("Make_Hash", 1, lambda value: zlib.crc32(value.encode()))
        expected = {
            "POLICY_CSC_RURAL_CRAFTS": "CIVIC_EARLY_EMPIRE",
            "POLICY_CSC_MARKET_RIGHTS": "CIVIC_MEDIEVAL_FAIRES",
            "POLICY_CSC_JOURNEYMEN": "CIVIC_GUILDS",
            "POLICY_CSC_ARMY_COMMISSARIAT": "CIVIC_MERCANTILISM",
            "POLICY_CSC_EXPORT_BOUNTIES": "CIVIC_COLONIALISM",
            "POLICY_CSC_GREAT_EXHIBITIONS": "CIVIC_CULTURAL_HERITAGE",
            "POLICY_CSC_ASSIZE_OF_BREAD": "CIVIC_FEUDALISM",
            "POLICY_CSC_CLOTH_HALLS": "CIVIC_MEDIEVAL_FAIRES",
            "POLICY_CSC_PHARMACOPOEIAS": "CIVIC_THE_ENLIGHTENMENT",
        }
        db.executemany("DELETE FROM Policies WHERE PolicyType=?", [(card,) for card in expected])
        for path in ("Lua_UI/Adjacencies/CSC_AdjacencySchema.sql", "Data/CSC_Policies.sql"):
            db.executescript((ROOT / "Civ Supply Chains" / path).read_text(encoding="utf-8-sig"))
        unlocks = """SELECT PolicyType,COALESCE(PrereqCivic,PrereqTech) FROM Policies
            WHERE PolicyType IN (?,?,?,?,?,?,?,?,?) AND (PrereqCivic IS NULL) != (PrereqTech IS NULL)"""
        self.assertEqual(dict(db.execute(unlocks, tuple(expected))), expected)
        db.executescript((ROOT / "Civ Supply Chains/ModSupport/ModSupport_6T.sql").read_text(encoding="utf-8-sig"))
        expected["POLICY_CSC_CLOTH_HALLS"] = "CIVIC_6T_ESTATES"
        expected["POLICY_CSC_MARKET_RIGHTS"] = "CIVIC_6T_MERCHANT_LEAGUES"
        self.assertEqual(dict(db.execute(unlocks, tuple(expected))), expected)
        for name, tech, civic in [
            ("BAKERS_BAKERY", None, "CIVIC_6T_MERCHANT_LEAGUES"),
            ("TAILORS_TAILOR", None, "CIVIC_6T_ESTATES"),
            ("APOTHECARIES_HERBALIST", "TECH_6T_CALENDAR", None),
            ("APOTHECARIES_APOTHECARY", None, "CIVIC_6T_MONASTICISM"),
            ("APOTHECARIES_ALCHEMIST", "TECH_6T_ALCHEMY", None),
        ]:
            self.assertEqual(db.execute("SELECT PrereqTech,PrereqCivic FROM Buildings WHERE BuildingType=?",
                                        ("BUILDING_CSC_" + name,)).fetchall(), [(tech, civic)])
        for building in ("APOTHECARY", "ALCHEMIST"):
            self.assertEqual(db.execute("SELECT PrereqBuilding FROM BuildingPrereqs WHERE Building=?",
                                        ("BUILDING_CSC_APOTHECARIES_" + building,)).fetchall(),
                             [("BUILDING_CSC_APOTHECARIES_HERBALIST",)])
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
