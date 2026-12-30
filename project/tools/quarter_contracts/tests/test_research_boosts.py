"""Standard and Grand Eras research objectives. Native eligibility still needs a game."""
import json
from pathlib import Path
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[4]
MOD = ROOT / "Civ Supply Chains"
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks.design_text import effective_text, text_actions
from quarter_checks.tailors_assertions import _runtime_database


class ResearchBoostTests(unittest.TestCase):
    def test_tree_selection(self):
        manifest = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8"))
        actions = {a["id"]: a for a in manifest["blocks"]["inGameActions"]}
        standard = actions["CSC_StandardResearchObjectives"]
        self.assertEqual(standard["criteria"], ["NoGrandEras"])
        self.assertEqual(standard["files"], ["Data/CSC_StandardResearchBoosts.sql"])
        for key, path in (("CSC_ResearchObjectives", "Data/CSC_ResearchBoosts.sql"),
                          ("CSC_ResearchBoosts", "Lua_UI/CSC_ResearchBoosts.lua")):
            self.assertFalse(actions[key].get("criteria"))
            self.assertEqual(actions[key]["files"], [path])
        for key in ("CSC_BuildingTransactionProcessor", "ModSupport_6T", "CSC_StandardResearchObjectives"):
            self.assertGreater(int(actions["CSC_ResearchObjectives"]["properties"]["LoadOrder"]),
                               int(actions[key]["properties"]["LoadOrder"]))

    def clean_snapshot(self):
        path = _runtime_database()
        if not path.is_file():
            self.skipTest("Set CSC_GAMEPLAY_DATABASE to a standard-tree CSC snapshot")
        src = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        self.addCleanup(src.close)
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        src.backup(db)
        q = db.execute
        if not q("SELECT 1 FROM Buildings WHERE BuildingType='BUILDING_CSC_APOTHECARIES_HERBALIST'").fetchone():
            self.skipTest("Requires the three playable Quarters")
        if q("SELECT 1 FROM Technologies WHERE TechnologyType='TECH_6T_SPINNING_WHEEL'").fetchone():
            self.skipTest("Requires a standard tree")
        # Also support snapshots taken after loading this branch.
        db.executescript("""
            DELETE FROM BuildingModifiers WHERE ModifierId GLOB 'MOD_CSC_BOOST_*';
            DELETE FROM ModifierArguments WHERE ModifierId GLOB 'MOD_CSC_BOOST_*';
            DELETE FROM Modifiers WHERE ModifierId GLOB 'MOD_CSC_BOOST_*';
            DELETE FROM RequirementSetRequirements WHERE RequirementSetId GLOB 'REQSET_CSC_BOOST_*';
            DELETE FROM RequirementSets WHERE RequirementSetId GLOB 'REQSET_CSC_BOOST_*';
            DELETE FROM RequirementArguments WHERE RequirementId='REQ_CSC_BOOST_ADJ_AMPHITHEATER';
            DELETE FROM Requirements WHERE RequirementId='REQ_CSC_BOOST_ADJ_AMPHITHEATER';
            PRAGMA foreign_keys=ON;
        """)
        db.executescript("""
            UPDATE Boosts SET TriggerDescription='LOC_BOOST_TRIGGER_NAVAL_TRADITION',
                BoostClass='BOOST_TRIGGER_KILL_WITH', Unit1Type='UNIT_QUADRIREME' WHERE CivicType='CIVIC_NAVAL_TRADITION';
            UPDATE Boosts SET TriggerDescription='LOC_BOOST_TRIGGER_CHEMISTRY',
                BoostClass='BOOST_TRIGGER_HAVE_ALLIANCE_LEVEL_X', NumItems=2 WHERE TechnologyType='TECH_CHEMISTRY';
            UPDATE Boosts SET TriggerDescription='LOC_BOOST_TRIGGER_FEUDALISM',
                BoostClass='BOOST_TRIGGER_HAVE_X_IMPROVEMENTS', ImprovementType='IMPROVEMENT_FARM',
                NumItems=6 WHERE CivicType='CIVIC_FEUDALISM';
            UPDATE Boosts SET TriggerDescription='LOC_BOOST_TRIGGER_GUILDS',
                BoostClass='BOOST_TRIGGER_HAVE_X_BUILDINGS', BuildingType='BUILDING_MARKET',
                NumItems=2 WHERE CivicType='CIVIC_GUILDS';
            UPDATE Boosts SET TriggerDescription='LOC_BOOST_TRIGGER_OPERA_BALLET',
                BoostClass='BOOST_TRIGGER_HAVE_X_BUILDINGS', BuildingType='BUILDING_MUSEUM_ART',
                NumItems=1 WHERE CivicType='CIVIC_OPERA_BALLET';
        """)
        return db

    def test_grand_eras_objectives(self):
        db = self.clean_snapshot()
        q = db.execute
        # Mirror 6T Core's boost migration without requiring a Workshop install.
        db.executescript("""
            PRAGMA foreign_keys=OFF;
            CREATE TABLE IF NOT EXISTS CivicSpecialUnlockables
                (Unlockable PRIMARY KEY, PrereqCivic, Description, Background, Icon, Civilopedia);
            CREATE TABLE IF NOT EXISTS TechSpecialUnlockables
                (Unlockable PRIMARY KEY, PrereqTech, Description, Background, Icon, Civilopedia);
            UPDATE Boosts SET TechnologyType='TECH_6T_PHYSICS' WHERE TechnologyType='TECH_CHEMISTRY';
            INSERT INTO Boosts (TechnologyType,Boost,BoostClass,TriggerDescription,TriggerLongDescription,BoostingCivicType)
            VALUES ('TECH_6T_ALCHEMY',50,'BOOST_TRIGGER_CULTURVATE_CIVIC','LOC_BOOST_TRIGGER_6T_ALCHEMY','old','CIVIC_DIVINE_RIGHT'),
                   ('TECH_6T_REFRIGERATION',40,'BOOST_TRIGGER_CULTURVATE_CIVIC','LOC_BOOST_TRIGGER_6T_REFRIGERATION','old','CIVIC_PROFESSIONAL_SPORTS'),
                   ('TECH_CHEMISTRY',40,'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH','steal','old',NULL);
            INSERT INTO Boosts (CivicType,Boost,BoostClass,TriggerDescription,TriggerLongDescription,BuildingType,NumItems)
            VALUES ('CIVIC_6T_CONSUMERISM',40,'BOOST_TRIGGER_HAVE_X_BUILDINGS','LOC_BOOST_TRIGGER_6T_CONSUMERISM','old','BUILDING_SEAPORT',2);
        """)
        script = (MOD / "ModSupport/ModSupport_6T.sql").read_text(encoding="utf-8-sig")
        script += "\n" + (MOD / "Data/CSC_ResearchBoosts.sql").read_text(encoding="utf-8-sig")
        db.executescript("""SAVEPOINT other;
            UPDATE Boosts SET TriggerDescription='LOC_BOOST_TRIGGER_6T_REFRIGERATION_BREWERY'
                WHERE TechnologyType='TECH_6T_REFRIGERATION';
            UPDATE Boosts SET NumItems=3 WHERE CivicType='CIVIC_6T_CONSUMERISM';
            UPDATE Boosts SET BoostingCivicType='CIVIC_FEUDALISM' WHERE TechnologyType='TECH_6T_ALCHEMY';
        """ + script)
        self.assertEqual(q("SELECT COUNT(*) FROM Boosts WHERE TriggerDescription GLOB 'LOC_CSC_6T_*'").fetchone(), (1,))
        q("ROLLBACK TO other")
        q("RELEASE other")
        db.executescript(script)
        text = effective_text(text_actions(ROOT), {"ModSupport_6T"})
        for name in ("FEUDALISM", "GUILDS", "OPERA_BALLET", "6T_CONSUMERISM", "6T_ALCHEMY", "6T_REFRIGERATION", "6T_SPINNING_WHEEL"):
            tech = name in ("6T_ALCHEMY", "6T_REFRIGERATION", "6T_SPINNING_WHEEL")
            kind = ("TECH_" if tech else "CIVIC_") + name
            row = q("""SELECT TriggerDescription,TriggerLongDescription,BoostClass,BoostingCivicType,BuildingType,
                       ImprovementType,NumItems,Boost FROM Boosts WHERE COALESCE(CivicType,TechnologyType)=?""", (kind,)).fetchone()
            self.assertEqual(row[:2], (f"LOC_CSC_{name}_TRIGGER", f"LOC_CSC_{name}_STORY"))
            self.assertTrue(text[row[0]] and text[row[1]])
            if name == "6T_SPINNING_WHEEL":
                self.assertEqual(row[2:], ("BOOST_TRIGGER_HAVE_X_BUILDINGS", None, "BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP", None, 2, 40))
            else:
                self.assertEqual(row[2:], ("BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH", None, None, None, 1, 50 if name=="6T_ALCHEMY" else 40))
        self.assertEqual(q("SELECT Unit1Type FROM Boosts WHERE CivicType='CIVIC_NAVAL_TRADITION'").fetchone(), ("UNIT_QUADRIREME",))
        self.assertEqual(q("SELECT TriggerDescription FROM Boosts WHERE TechnologyType='TECH_CHEMISTRY'").fetchone(), ("steal",))
        self.assertEqual(q("""SELECT BuildingType,OwnerRequirementSetId FROM BuildingModifiers JOIN Modifiers USING(ModifierId)
            WHERE ModifierId IN ('MOD_CSC_BOOST_6T_ALCHEMY','MOD_CSC_BOOST_CHEMISTRY','MOD_CSC_BOOST_NAVAL_TRADITION')""").fetchall(),
            [("BUILDING_CSC_APOTHECARIES_HERBALIST","REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ")])

    def test_native_requirements_and_objective_ownership(self):
        db = self.clean_snapshot()
        q = db.execute
        script = (MOD / "Data/CSC_StandardResearchBoosts.sql").read_text(encoding="utf-8-sig")
        script += "\n" + (MOD / "Data/CSC_ResearchBoosts.sql").read_text(encoding="utf-8-sig")
        # Preserve a modified objective even when the class and building match.
        q("UPDATE Boosts SET TriggerDescription='custom' WHERE CivicType='CIVIC_GUILDS'")
        db.executescript("SAVEPOINT custom_objective;\n" + script)
        self.assertEqual(q("SELECT TriggerDescription FROM Boosts WHERE CivicType='CIVIC_GUILDS'").fetchone(), ("custom",))
        q("ROLLBACK TO custom_objective")
        q("RELEASE custom_objective")
        q("""UPDATE Boosts SET TriggerDescription='LOC_BOOST_TRIGGER_GUILDS', Boost=50,
             BoostClass='BOOST_TRIGGER_HAVE_X_BUILDINGS', BuildingType='BUILDING_MARKET', NumItems=2
             WHERE CivicType='CIVIC_GUILDS'""")
        db.executescript(script)
        self.assertEqual(q("PRAGMA foreign_key_check").fetchall(), [])
        text = effective_text(text_actions(ROOT), set())
        for name in ("FEUDALISM", "NAVAL_TRADITION", "GUILDS", "OPERA_BALLET", "CHEMISTRY"):
            kind = ("TECH_" if name == "CHEMISTRY" else "CIVIC_") + name
            row = q("""SELECT BoostClass, TriggerDescription, TriggerLongDescription,
                       ImprovementType, Unit1Type, BuildingType FROM Boosts
                       WHERE COALESCE(CivicType,TechnologyType)=?""", (kind,)).fetchone()
            self.assertEqual(row, ("BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH", f"LOC_CSC_{name}_TRIGGER",
                                   f"LOC_CSC_{name}_STORY", None, None, None))
            self.assertTrue(text[row[1]] and text[row[2]])
        self.assertEqual(q("SELECT Boost FROM Boosts WHERE CivicType='CIVIC_GUILDS'").fetchone(), (50,))
        rows = q("""SELECT BuildingType, Value, RequirementId FROM BuildingModifiers
                    JOIN Modifiers USING (ModifierId) JOIN ModifierArguments USING (ModifierId)
                    JOIN RequirementSetRequirements ON RequirementSetId=OwnerRequirementSetId
                    WHERE ModifierId GLOB 'MOD_CSC_BOOST_*' AND Name='Key'""")
        gates = {}
        for producer, key, req in rows:
            gates.setdefault((producer.removeprefix("BUILDING_CSC_"), key.removeprefix("CSC_BOOST_")), set()).add(req)
        expected = {}
        for key, producers, customer in [
            ("FEUDALISM", ["BAKERS_WATER_MILL", "BAKERS_WIND_MILL"], "BAKERS_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER"),
            ("NAVAL_TRADITION", ["TAILORS_TEXTILE_WORKSHOP"], "TAILORS_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER"),
            ("OPERA_BALLET", ["TAILORS_FASHION_HOUSE"], "BOOST_ADJ_AMPHITHEATER"),
            ("CHEMISTRY", ["APOTHECARIES_ALCHEMIST"], "APOTHECARIES_HAS_ADJ_STAGE_4_SERVICE_CUSTOMER"),
        ]:
            for producer in producers:
                trade = producer.split("_")[0]
                supply = "REQ_CSC_" + trade
                if key in ("FEUDALISM", "NAVAL_TRADITION"):
                    supply += "_ADJ_PLOT_HAS_IMPROVED_BASE"
                    expected[producer, "GUILDS_" + trade] = {supply}
                else:
                    supply += "_STAGE_4_SUPPLY_PREREQ"
                expected[producer, key] = {supply, "REQ_CSC_" + customer}
        expected["APOTHECARIES_HERBALIST", "GUILDS_APOTHECARIES"] = {"REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE"}
        self.assertEqual(gates, expected)
        self.assertEqual(q("""SELECT Value FROM RequirementArguments WHERE RequirementId='REQ_CSC_BOOST_ADJ_AMPHITHEATER'
                              AND Name='RequirementSetId'""").fetchone(), ("REQSET_CSC_TAILORS_ADJ_THEATER_AMPHITHEATER",))

    def test_gameplay_awards(self):
        from lupa import LuaRuntime
        lua = LuaRuntime()
        lua.execute("""
            local function event()
                local e={}
                e.Add=function(fn) e.fire=fn end
                return e
            end
            GameEvents={PlayerTurnStarted=event(), BuildingConstructed=event(), BuildingPillageStateChanged=event()}
            Events={BuildingAddedToMap=event(), ImprovementAddedToMap=event(), ImprovementChanged=event()}
            Map={GetPlot=function() return {GetOwner=function() return 7 end} end}
            local rows={}
            GameInfo={Technologies={}, Civics={}, Boosts=function()
                local i=0
                return function() i=i+1 return rows[i] end
            end}
            for i,k in ipairs({'FEUDALISM','NAVAL_TRADITION','GUILDS','OPERA_BALLET','CHEMISTRY'}) do
                local tech=i==5
                local name=(tech and 'TECH_' or 'CIVIC_')..k
                local catalog=tech and GameInfo.Technologies or GameInfo.Civics
                catalog[name]={Index=i}
                rows[i]={[tech and 'TechnologyType' or 'CivicType']=name,
                         BoostClass='BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
                         TriggerDescription='LOC_CSC_'..k..'_TRIGGER'}
            end
            local function city()
                return {GetProperty=function(self,k) return self[k] end}
            end
            a,b=city(),city()
            grants,earned,finished={},{},{}
            local function research(tech)
                return {HasBoostBeenTriggered=function(_,i) return earned[i] end,
                    [tech and 'HasTech' or 'HasCivic']=function(_,i) return finished[i] end,
                    TriggerBoost=function(_,i,source)
                        assert(source==0 and (i==5)==tech and not earned[i])
                        earned[i]=true
                        table.insert(grants,i)
                    end}
            end
            local culture,techs=research(false),research(true)
            Players={[7]={IsMajor=function() return true end,IsAlive=function() return true end,
                GetCulture=function() return culture end,GetTechs=function() return techs end,
                GetCities=function() return {Members=function() return ipairs({a,b}) end} end}}
            function tick() GameEvents.PlayerTurnStarted.fire(7) end
            function override() rows[2].TriggerDescription='OTHER' end
            function grandEras()
                rows[5].TechnologyType='TECH_6T_ALCHEMY'
                rows[5].TriggerDescription='LOC_CSC_6T_ALCHEMY_TRIGGER'
                GameInfo.Technologies.TECH_6T_ALCHEMY={Index=5}
                grants={} earned={[3]=true} finished={[1]=true,[4]=true}
            end
        """)
        script = (MOD / "Lua_UI/CSC_ResearchBoosts.lua").read_text(encoding="utf-8-sig")
        lua.execute(script)
        lua.execute("""
            a.CSC_BOOST_GUILDS_BAKERS=1 b.CSC_BOOST_GUILDS_BAKERS=1
            tick() tick() assert(#grants==0)
            a.CSC_BOOST_GUILDS_BAKERS=0 b.CSC_BOOST_GUILDS_BAKERS=0
            b.CSC_BOOST_GUILDS_APOTHECARIES=1
            GameEvents.BuildingConstructed.fire(7) assert(#grants==0)
            a.CSC_BOOST_GUILDS_TAILORS=1 a.CSC_BOOST_NAVAL_TRADITION=1
            Events.ImprovementAddedToMap.fire(4,5,6,7)
            assert(table.concat(grants,',')=='2,3')
            b.CSC_BOOST_FEUDALISM=1 Events.BuildingAddedToMap.fire(4,5,6,7)
            a.CSC_BOOST_OPERA_BALLET=1 GameEvents.BuildingPillageStateChanged.fire(7)
            b.CSC_BOOST_CHEMISTRY=1 tick() tick()
            assert(table.concat(grants,',')=='2,3,1,4,5')
            override() grants={} earned={[4]=true} finished={[1]=true,[5]=true}
        """)
        lua.execute(script)
        lua.execute("tick() assert(table.concat(grants,',')=='3')")

        lua.execute("grandEras()")
        lua.execute(script)
        lua.execute("tick() assert(#grants==0) a.CSC_BOOST_6T_ALCHEMY=1 tick() tick() assert(#grants==1 and grants[1]==5)")
