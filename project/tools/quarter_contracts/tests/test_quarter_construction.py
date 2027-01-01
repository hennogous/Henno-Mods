"""Verify construction wiring and UI arithmetic. Native stacking still needs a game."""
from itertools import permutations
import json
from pathlib import Path
import re
import sqlite3
import unittest

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

ROOT = Path(__file__).resolve().parents[4]
MOD = ROOT / "Civ Supply Chains"
SQL = "Data/CSC_Q_ALL_Construction.sql"
UI = "Lua_UI/ToolTipLoader_CSCQuarterConstruction.lua"
QUARTERS = ("BAKERS", "TAILORS", "APOTHECARIES")
TYPES = tuple(f"DISTRICT_CSC_{q}_QUARTER" for q in QUARTERS)


def source(path):
    return (MOD / path).read_text(encoding="utf-8-sig")


class QuarterConstructionTests(unittest.TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE Types(Type PRIMARY KEY, Kind);
            CREATE TABLE DynamicModifiers(ModifierType PRIMARY KEY, CollectionType, EffectType);
            CREATE TABLE Modifiers(ModifierId PRIMARY KEY, ModifierType, SubjectStackLimit);
            CREATE TABLE ModifierArguments(ModifierId, Name, Value, PRIMARY KEY(ModifierId, Name));
            CREATE TABLE DistrictModifiers(DistrictType, ModifierId, PRIMARY KEY(DistrictType, ModifierId));
            CREATE TABLE CivilopediaPageLayoutChapters(PageLayoutId, ChapterId, SortIndex);
            CREATE TABLE CivilopediaPageChapterHeaders(SectionId, PageId, ChapterId, Header);
            CREATE TABLE CivilopediaPageChapterParagraphs(SectionId, PageId, ChapterId, Paragraph, SortIndex);
            CREATE TABLE LocalizedText(Language, Tag PRIMARY KEY, Text);
        """)
        db.executescript(source("Data/CSC_Q_ALL_Schema.sql"))
        for quarter in QUARTERS:
            row = re.search(r"INSERT OR IGNORE INTO Districts\s*\((.*?)\)\s*VALUES.*?;",
                            source(f"Data/CSC_Q_{quarter}.sql"), re.S)
            db.execute(f"CREATE TABLE IF NOT EXISTS Districts({row[1]})")
            db.execute(row[0])
        db.execute("INSERT INTO Districts(DistrictType) VALUES ('DISTRICT_CAMPUS')")
        db.executescript(source(SQL))
        db.executescript(source("Text/CSC_QUARTERS_TEXT.sql"))

    def test_load_order_and_pages(self):
        data = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text())
        actions = data["blocks"]["inGameActions"]
        construction, = [a for a in actions if SQL in a.get("files", [])]
        self.assertEqual(construction["type"], "UpdateDatabase")
        self.assertFalse(construction.get("criteria"))
        definitions = next(a for a in actions if a["id"] == "CSC_Q_ALL_Definitions")
        self.assertGreater(int(construction["properties"]["LoadOrder"]), int(definitions["properties"]["LoadOrder"]))
        self.assertTrue(any(a["type"] == "ImportFiles" and UI in a["files"] for a in actions))
        pages = self.db.execute("""
            SELECT PageId, body.Text FROM CivilopediaPageChapterParagraphs
            JOIN CivilopediaPageChapterHeaders USING (SectionId, PageId, ChapterId)
            JOIN LocalizedText title ON title.Tag=Header
            JOIN LocalizedText body ON body.Tag=Paragraph
            WHERE SectionId='DISTRICTS' AND ChapterId='CSCCONSTRUCTION'
        """).fetchall()
        self.assertCountEqual([page for page, _ in pages], TYPES)
        # Districts reuse the concept chapter. Its prose describes effective
        # costs, while test_city_rates_in_every_order checks the actual rates.
        for page, body in pages:
            self.assertRegex(body, r"\b60\b", page)
            self.assertRegex(body, r"\b30\b", page)

    def test_overview_chapters_match_localization(self):
        # Native Simple pages discover their text by layout chapter ID.
        # A renamed chapter can otherwise silently disappear from the game.
        layout = source("Text/CSC_QUARTERS_PEDIA.sql")
        for statement in re.findall(r"INSERT OR REPLACE INTO CivilopediaPageLayoutChapters\b[^;]+;", layout):
            self.db.execute(statement)
        registered = set(self.db.execute("""
            SELECT substr(PageLayoutId, length('CSC_OVERVIEW_')+1), ChapterId
            FROM CivilopediaPageLayoutChapters WHERE PageLayoutId GLOB 'CSC_OVERVIEW_*'
        """))
        localized = {tuple(tag.removeprefix("LOC_PEDIA_CONCEPTS_PAGE_CSC_")
                           .removesuffix("_TITLE").split("_CHAPTER_"))
                     for tag, in self.db.execute("""
                         SELECT Tag FROM LocalizedText
                         WHERE Tag GLOB 'LOC_PEDIA_CONCEPTS_PAGE_CSC_*_CHAPTER_*_TITLE'
                     """)}
        self.assertEqual(registered, localized)
        # Civ VI drops colour-wrapped words from the map banner even though
        # the same markup works in the body and in the navigation list.
        for tag, title in self.db.execute("""
            SELECT Tag, Text FROM LocalizedText
            WHERE Tag GLOB 'LOC_PEDIA_CONCEPTS_PAGE_CSC_*_TITLE'
        """):
            self.assertNotIn("[COLOR:", title, tag)

    def test_city_rates_in_every_order(self):
        rows = self.db.execute("""
            SELECT DistrictType FROM Districts WHERE Cost=60 AND CostProgressionModel='NO_COST_PROGRESSION'
            AND CostProgressionParam1=0 AND OnePerCity=1
        """)
        self.assertCountEqual([row[0] for row in rows], TYPES)
        links = self.db.execute("""
            SELECT d.DistrictType, target.Value, ModifierId, SubjectStackLimit, amount.Value
            FROM DistrictModifiers d JOIN Modifiers USING (ModifierId) JOIN DynamicModifiers USING (ModifierType)
            JOIN ModifierArguments target USING (ModifierId) JOIN ModifierArguments amount USING (ModifierId)
            WHERE target.Name='DistrictType' AND amount.Name='Amount'
            AND CollectionType='COLLECTION_OWNER_CITY' AND EffectType='EFFECT_ADJUST_DISTRICT_PRODUCTION'
        """).fetchall()
        self.assertEqual(len(links), 12)
        self.assertTrue(all(s in TYPES and t in TYPES and s != t for s, t, *_ in links))
        amounts = {key: value for _, _, key, _, value in links}
        for order in permutations(TYPES):
            for index, target in enumerate(order):
                stacks = {}
                for src, dst, key, cap, amount in links:
                    if src in order[:index] and dst == target:
                        stacks[key] = min(cap, stacks.get(key, 0) + 1)
                rate = sum(amounts[key] * n for key, n in stacks.items())
                self.assertEqual(rate, (0, -33, -50)[index])

    @unittest.skipIf(LuaRuntime is None, "requires Lupa")
    def test_selected_city_tooltip(self):
        lua = LuaRuntime()
        g = lua.globals()
        g.rules = lua.table_from([lua.table_from(dict(zip(("DistrictType", "SubjectStackLimit", "Amount"), r)))
                                  for r in self.db.execute("SELECT DistrictType, SubjectStackLimit, Amount "
                                                           "FROM CSC_QuarterConstructionPenalties")])
        g.keys = lua.table_from(TYPES)
        lua.execute("""
            GameInfo = {Districts={}, CSC_QuarterConstructionPenalties=function()
                local i=0; return function() i=i+1; return rules[i] end
            end}
            for i,key in ipairs(keys) do
                local row={Index=i, DistrictType=key}
                GameInfo.Districts[i]=row; GameInfo.Districts[key]=row
            end
            g_ToolTipGenerators={KIND_DISTRICT=function() return 'stock' end}
            Game={GetLocalPlayer=function() return 1 end}
            UI={GetHeadSelectedCity=function() return selected end}
            Locale={Lookup=function(tag,rate,n) return tag..':'..(rate or 0)..':'..(n or 0) end}
            function city(owner,states)
                function states:HasDistrict(i) return self[i]~=nil end
                function states:IsComplete(i) return self[i]~='placed' end
                function states:IsPillaged(i) return self[i]=='pillaged' end
                return {GetOwner=function() return owner end,GetDistricts=function() return states end}
            end
        """)
        lua.execute(source(UI))
        lua.execute("""
            assert(not g_ToolTipGenerators.DISTRICT_CAMPUS)
            for i,key in ipairs(keys) do
                local tip = g_ToolTipGenerators[key]
                local a,b = i%3+1,(i+1)%3+1
                selected = nil
                assert(tip(key,1)=='stock')
                selected = city(2,{[a]='built'})
                assert(tip(key,1)=='stock')
                selected = city(1,{[a]='built',[b]='built',[i]='placed'})
                assert(tip(key,1):match('PENALTY:%-50:2$'))
                assert(tip(key,1,true)=='stock')
                selected = city(1,{[a]='built',[b]='placed'})
                assert(tip(key,1):match('PENALTY:%-33:1$'))
                selected = city(1,{[a]='pillaged'})
                assert(tip(key,1):match('FIRST_CONSTRUCTION:0:0$'))
                selected = city(1,{[i]='pillaged',[b]='built'})
                assert(tip(key,1)=='stock')
            end
        """)
