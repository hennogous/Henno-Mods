"""Verify the optional BBG 7.5.1 mill cleanup and selected Trader totals."""
import json
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

import validate as v


class BetterBalancedGameTests(unittest.TestCase):
    def test_release_gates_and_order(self):
        manifest = json.loads(v.read(v.ROOT / "project/modbuddy/CivSupplyChains.actions.json"))["blocks"]
        criteria = {row["attributes"]["id"]: row for row in manifest["actionCriteria"]}
        self.assertEqual(criteria["BetterBalancedGameMod"]["children"], [
            {"tag": "ModInUse", "text": "cb84075d-5007-4207-b662-c35a5f7be260"}
        ])
        actions = {row["id"]: row for row in manifest["inGameActions"]}
        for key, after in [("CSC_BBG_Mills", 11614), ("CSC_BBG_UnitPanel", 19999)]:
            self.assertEqual(actions[key]["criteria"], ["BetterBalancedGameMod"])
            self.assertGreater(int(actions[key]["properties"]["LoadOrder"]), after)
        self.assertEqual(actions["CSC_BBG_Mills"]["files"], ["ModSupport/ModSupport_BBG.sql"])
        panel = actions["CSC_BBG_UnitPanel"]["properties"]
        self.assertEqual(panel["LuaContext"], "UnitPanel")
        self.assertEqual(panel["LuaReplace"], "ModSupport/CSC_BBG_UnitPanel.lua")

    def test_only_obsolete_mill_links_removed(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE Buildings(BuildingType TEXT PRIMARY KEY);
            CREATE TABLE BuildingModifiers(BuildingType TEXT, ModifierId TEXT);
            INSERT INTO Buildings VALUES ('BUILDING_WATER_MILL'), ('BUILDING_PALGUM');
            INSERT INTO BuildingModifiers VALUES
                ('BUILDING_WATER_MILL', 'BBG_WATERMILL_PRODUCTION_FARM'),
                ('BUILDING_WATER_MILL', 'BBG_WATERMILL_PRODUCTION_TERRACE_FARM'),
                ('BUILDING_PALGUM', 'BBG_WATERMILL_PRODUCTION_FARM');
        """)
        patch = v.read(v.MOD / "ModSupport/ModSupport_BBG.sql")
        db.executescript(patch)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM BuildingModifiers").fetchone(), (3,))
        db.execute("DELETE FROM Buildings WHERE BuildingType = 'BUILDING_WATER_MILL'")
        db.executescript(patch)
        self.assertEqual(db.execute("SELECT * FROM BuildingModifiers").fetchall(),
                         [("BUILDING_PALGUM", "BBG_WATERMILL_PRODUCTION_FARM")])

    def test_messenger_is_local_established_in_minor_only(self):
        lua = LuaRuntime()
        lua.execute("""
            function include(name) assert(name == "UnitPanel_Expansion2") end
            Game = {GetLocalPlayer=function() return 0 end}
            GameInfo = {Yields={YIELD_FOOD={Index=4}, YIELD_PRODUCTION={Index=0}}}
            Players = {[7]={IsMinor=function() return minor end}}
        """)
        lua.execute(v.read(v.MOD / "ModSupport/CSC_BBG_UnitPanel.lua"))
        lua.execute("""
            local function check(isMinor, owner, established, name, extra)
                minor = isMinor
                local gov = {GetOwner=function() return owner end,
                    IsEstablished=function() return established end, GetName=function() return name end}
                local city = {GetOwner=function() return 7 end,
                    GetAllAssignedGovernors=function() return {gov,gov} end}
                local yields = {[4]=3, [1]=5}
                CSC_UnitPanel_AddMessengerYields(city, yields)
                assert(yields[4]==3+extra and (yields[0] or 0)==extra and yields[1]==5)
            end
            local amani = "LOC_GOVERNOR_THE_AMBASSADOR_NAME"
            check(true, 0, true, amani, 2)
            check(false, 0, true, amani, 0)
            check(true, 1, true, amani, 0)
            check(true, 0, false, amani, 0)
            check(true, 0, true, "OTHER", 0)
        """)
