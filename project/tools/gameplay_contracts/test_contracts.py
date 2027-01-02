"""Negative controls for the same checks that run on both research trees."""
import sqlite3
import unittest

import yaml
from lupa.lua51 import LuaRuntime

import validate as v


class ContractTests(unittest.TestCase):
    def test_policy_formatting_does_not_change_the_roster(self):
        spec = yaml.safe_load(v.read(v.SPECS / "policies.yaml"))
        md = v.read(v.ROOT / spec["source"]).replace("**", "").replace(" | ", "|")
        loc = v.localized()
        v.policies(self.db, spec, md, loc, True)
        with self.assertRaisesRegex(ValueError, "Food Subsidies"):
            v.policies(self.db, spec, md.replace("Food Subsidies", "Unknown"), loc, True)
        with self.assertRaisesRegex(ValueError, "Guild Charters"):
            v.policies(self.db, spec, md.replace("State Workforce", "Wrong civic"), loc, True)

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        v.populate(self.db, True, v.actions())

    def rejects(self, name, change, reason):
        spec = yaml.safe_load(v.read(v.SPECS / (name + ".yaml")))
        md = v.read(v.ROOT / spec["source"])
        verify = v.CHECKS[name]
        loc = v.localized()
        verify(self.db, spec, md, loc, True)
        self.db.executescript(change)
        with self.assertRaisesRegex(ValueError, reason):
            verify(self.db, spec, md, loc, True)

    def test_pantheon_does_not_stack_material_tags(self):
        self.rejects("pantheons", """UPDATE RequirementSets SET RequirementSetType='REQUIREMENTSET_TEST_ALL'
            WHERE RequirementSetId='REQSET_CSC_BAKERS_PANTHEON_MATERIAL'""", "Lady of the Hearth")

    def test_surplus_logistics_reduces_domestic_food(self):
        self.rejects("policies", """UPDATE ModifierArguments SET Value=2
            WHERE ModifierId='SURPLUS_LOGISTICS_TRADE_ROUTE_FOOD' AND Name='Amount'""",
            "Surplus Logistics domestic Food")

    def test_surplus_logistics_keeps_growth(self):
        self.rejects("policies", """UPDATE ModifierArguments SET Value=10
            WHERE ModifierId='SURPLUS_LOGISTICS_EXTRA_GROWTH' AND Name='Amount'""",
            "Surplus Logistics Growth")

    def test_replacements_cannot_stack_vanilla_modifiers(self):
        self.rejects("policies", """INSERT INTO GovernorPromotionModifiers VALUES
            ('GOVERNOR_PROMOTION_MERCHANT_TAX_COLLECTOR','TAX_COLLECTOR_ADJUST_CITIZEN_GPT')""",
            "replacement MERCHANT_TAX_COLLECTOR")

    def test_city_lights_keeps_regional_markets_and_customs_house(self):
        # City Lights replaces the vanilla description after CSC_CommonText.
        # Replay that order so a change to the base wording also checks its CL variant.
        promotion = "LOC_GOVERNOR_PROMOTION_MERCHANT_TAX_COLLECTOR_DESCRIPTION"
        house = "LOC_IMP_CL_CUSTOMES_HOUSE_DESCRIPTION"
        mod = v.ROOT / "Civ Supply Chains"
        with sqlite3.connect(":memory:") as loc:
            loc.execute("CREATE TABLE LocalizedText(Language,Tag,Text,PRIMARY KEY(Language,Tag))")
            loc.executescript(v.read(mod / "Text/CSC_ALL_TEXT.sql"))

            def text(tag):
                return loc.execute("SELECT Text FROM LocalizedText WHERE Language='en_US' AND Tag=?",
                                   (tag,)).fetchone()[0]

            base = text(promotion)
            self.assertNotIn("Customs House", base)
            loc.executemany("INSERT OR REPLACE INTO LocalizedText VALUES ('en_US',?,?)", [
                (promotion, "+2 Gold per Citizen. Allows the Customs House."),
                (house, "Requires Tax Collector and a Borough."),
            ])
            loc.executescript(v.read(mod / "ModSupport/ModSupport_CL_TEXT.sql"))
            self.assertTrue(text(promotion).startswith(base + "[NEWLINE]"))
            self.assertIn("Customs House", text(promotion))
            self.assertIn("Borough", text(promotion))
            self.assertEqual(text(house), "Requires Regional Markets and a Borough.")

    def test_regional_markets_retires_double_production(self):
        self.rejects("policies", """INSERT INTO Modifiers(ModifierId)
            VALUES ('MOD_CSC_BAKERS_MARKET_CREDIT_BIT_1')""", "no legacy Production multiplier")

    def test_exhibitions_require_distinct_goods(self):
        self.rejects("policies", """UPDATE RequirementArguments SET Value='CSC_ACTIVE_SERVICES_BIT_1'
            WHERE Name='PropertyName' AND Value='CSC_EXHIBITED_GOODS_BIT_1'""", "Great Exhibitions local Tourism")

    def test_policy_checks_specialty_input_rate(self):
        self.rejects("policies", """UPDATE ModifierArguments SET Value=2 WHERE Name='Amount'
            AND ModifierId = 'MOD_CSC_CARD_SCHOOL_SPEC_1_BUILDING'""", "INDUSTRIAL_SCHOOLS payouts")

    def test_policy_pays_the_purchasing_building(self):
        self.rejects("policies", """UPDATE ModifierArguments SET Value='MILL' WHERE Name='BuildingType'
            AND ModifierId = 'MOD_CSC_CARD_SCHOOL_SPEC_1_BUILDING'""", "school recipients")

    def test_grand_eras_does_not_use_standard_boost(self):
        self.rejects("boosts", """UPDATE Boosts SET NumItems=1
            WHERE TechnologyType='TECH_6T_SPINNING_WHEEL'""", "SPINNING_WHEEL")

    def test_extended_eras_restores_only_the_csc_spinning_wheel_amount(self):
        spec = yaml.safe_load(v.read(v.SPECS / "boosts.yaml"))
        md = v.read(v.ROOT / spec["source"])
        loc = v.localized()
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        v.populate(db, True, v.actions(), extended=True)
        v.boosts(db, spec, md, loc, True, extended=True)
        db.execute("UPDATE Boosts SET Boost=40 WHERE TechnologyType='TECH_6T_SPINNING_WHEEL'")
        with self.assertRaisesRegex(ValueError, "SPINNING_WHEEL boost"):
            v.boosts(db, spec, md, loc, True, extended=True)

        patch = v.read(v.MOD / "ModSupport/ModSupport_6T_ExtendedEras.sql")
        db.execute("UPDATE Boosts SET TriggerDescription='custom' WHERE TechnologyType='TECH_6T_SPINNING_WHEEL'")
        db.execute("UPDATE Boosts SET Boost=40 WHERE TechnologyType='TECH_6T_ALCHEMY'")
        before = db.execute("SELECT * FROM Boosts ORDER BY rowid").fetchall()
        db.executescript(patch)
        self.assertEqual(db.execute("SELECT * FROM Boosts ORDER BY rowid").fetchall(), before)

    def test_li_follows_pharmacologist(self):
        self.rejects("great-people", """UPDATE ModifierArguments SET Value='TECH_CHEMISTRY'
            WHERE ModifierId='MOD_CSC_GP_LI_EUREKA'""", "LI_EUREKA")

    def test_moments_score_per_type(self):
        self.rejects("historic-moments", """UPDATE Moments SET EraScore=2
            WHERE MomentType='MOMENT_CSC_THRIVING_APOTHECARIES'""", "Era Score")

    def test_editorial_changes_and_gameplay_values(self):
        spec = yaml.safe_load(v.read(v.SPECS / "great-people.yaml"))
        md = v.read(v.ROOT / spec["source"])
        loc = v.localized()
        edited = md.replace("200 Gold", "**200 Gold**").replace(
            "## Great People\n", "## Great People\n\n### The roster\n\nAn introduction.\n")
        v.people(self.db, spec, edited, loc, True)
        for before, after in [("200 Gold", "250 Gold"), ("+20% Production", "+20% Science"),
                              ("2 tiles", "3 tiles"), ("no naval units", "naval units")]:
            with self.subTest(before=before), self.assertRaises(ValueError):
                v.people(self.db, spec, md.replace(before, after), loc, True)

    def test_admiral_cannot_bypass_naval_exclusion(self):
        self.rejects("great-people", """UPDATE GreatPersonIndividuals SET ActionRequiresMissingBuildingType=NULL
            WHERE GreatPersonIndividualType='GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI'""", "naval exclusion")

    def test_admiral_radius(self):
        # Exercise the actual Lua predicate with axial hex coordinates. Supply
        # only the lookup and event APIs needed to load it and query one ship.
        lua = LuaRuntime()
        lua.execute("""
            local function empty() return {} end
            local function events() return {Add=empty} end
            Events=setmetatable({}, {__index=events})
            GameEvents=Events
            PlayerManager={GetAliveMajors=empty}
            local ids=setmetatable({}, {__index=function() return {Index=1} end})
            GameInfo={Districts=ids, Buildings=ids, GreatPersonIndividuals=ids,
                DistrictReplaces=function() return next,{} end, Units={
                    {Domain='DOMAIN_SEA'}, {Domain='DOMAIN_LAND'},
                    {Domain='DOMAIN_SEA',FormationClass='FORMATION_CLASS_CIVILIAN'}}}
            center={GetX=function() return 0 end, GetY=function() return 0 end}
            Map={GetPlotXYWithRangeCheck=function(x,y,dx,dy,limit)
                if math.max(math.abs(dx),math.abs(dy),math.abs(dx+dy)) <= limit then
                    return {x=x+dx,y=y+dy}
                end
            end}
            Units={GetUnitsInPlot=function(tile)
                if tile.x==shipX and tile.y==shipY then return {{GetType=function() return kind end}} end
            end}
        """)
        blocked = lua.execute(v.read(v.MOD / "Lua_UI/CSC_KilicAli.lua") +
            "\nreturn function(x,y,k) shipX,shipY,kind=x,y,k return hasShip(center) end")
        radius = yaml.safe_load(v.read(v.SPECS / "great-people.yaml"))["people"]["KILIC_ALI"]["clear_naval_radius"]
        for x in range(-radius-1, radius+2):
            for y in range(-radius-1, radius+2):
                self.assertEqual(blocked(x, y, 1), max(abs(x), abs(y), abs(x+y)) <= radius, (x, y))
        self.assertFalse(blocked(0, 0, 2))
        self.assertFalse(blocked(0, 0, 3))


if __name__ == "__main__":
    unittest.main()
