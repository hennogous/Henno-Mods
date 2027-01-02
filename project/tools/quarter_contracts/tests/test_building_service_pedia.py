"""Civilopedia-only Services, with tooltip text kept intact."""
import itertools
import re
import sqlite3
import sys
import unittest
from pathlib import Path

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

ROOT = Path(__file__).resolve().parents[4]
MOD = ROOT / "Civ Supply Chains"
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks.design_text import (
    BUILDINGS, REPLACEMENTS, customer_catalogue, effective_text, service_descriptions,
    text_actions, validate_civilopedia,
)


class BuildingServicesTests(unittest.TestCase):
    def test_description_and_chapter_partition(self):
        actions = text_actions(ROOT)
        sales, customers = customer_catalogue(ROOT)
        variants = ("ModSupport_LGD", "ModSupport_6T", "Monopolies_Mode")
        for flags in itertools.product((False, True), repeat=len(variants)):
            enabled = {key for key, active in zip(variants, flags) if active}
            garden, eras, industry = flags
            loc = effective_text(actions, enabled)
            self.assertEqual(validate_civilopedia(loc, sales, customers, garden), [])
            pages = service_descriptions(garden)
            self.assertEqual({k for k in loc if k.endswith("_CHAPTER_CSCSERVICES_TITLE")},
                             {f"LOC_PEDIA_PAGE_BUILDING_{p}_CHAPTER_CSCSERVICES_TITLE" for p in pages})
            for page, tag in pages.items():
                with self.subTest(page=page, enabled=enabled):
                    suffix = "BUILDING_" + page
                    prefix = "LOC_PEDIA_PAGE_" + suffix + "_CHAPTER_CSCSERVICES_"
                    self.assertEqual(loc[prefix + "TITLE"], "Services")
                    body = loc[prefix + "PARA_1"]
                    unlock, descriptions_text = body.split("[NEWLINE]", 1)
                    self.assertRegex(unlock, r"^At .+:$")
                    services = descriptions_text.split("[NEWLINE][NEWLINE]")
                    counts = {"CSC_TAILORS_FASHION_HOUSE": 4, "CSC_BAKERS_CAFE": 3 if garden else 2}
                    self.assertEqual(len(services), counts.get(page, 1))
                    self.assertNotIn("[ICON_BULLET]", body)
                    self.assertTrue(all(line and line == line.strip() and "[NEWLINE]" not in line
                                        for line in services))
                    if page == "CSC_TAILORS_TAILOR":
                        self.assertEqual(unlock, "At Patronage:" if eras else "At Divine Right:")
                    if page in ("CSC_TAILORS_TEXTILE_WORKSHOP", "CSC_TAILORS_FASHION_HOUSE"):
                        self.assertEqual("Industry" in loc[tag + "_PEDIA"], industry)
                    if tag + "_APPEND" in loc:
                        self.assertEqual(loc[tag + "_APPEND_PEDIA"], "[NEWLINE][NEWLINE]" + loc[tag + "_PEDIA"])
                    # All and only the original Service clauses move to the new chapter.
                    before = loc[tag].split("[NEWLINE]")
                    jobs = [line for line in before if " establishes " in line]
                    self.assertEqual(len(jobs), len(services))
                    for original, service in zip(jobs, services):
                        if original.startswith("At "):
                            heading, original = original.split(", ", 1)
                            self.assertEqual(unlock, heading + ":")
                        else:
                            self.assertIn(unlock, before)
                        if page in REPLACEMENTS:
                            customer = REPLACEMENTS[page].title()
                            article = "an " if customer == "Amphitheater" else "a "
                            replacement = "an " if page == "ALCHEMICAL_SOCIETY" else "a "
                            original = original.replace(article + customer, replacement + page.replace("_", " ").title())
                        self.assertEqual(original.lower(), service.lower())
                    regular = [line for line in before if line and line not in jobs and not line.startswith("At ")]
                    self.assertEqual(loc[tag + "_PEDIA"].removeprefix("[NEWLINE][NEWLINE]").split("[NEWLINE]"), regular)
                    section = "WONDERS" if page in ("BOLSHOI_THEATRE", "BROADWAY", "SYDNEY_OPERA_HOUSE") else "BUILDINGS"
                    story = loc[f"LOC_PEDIA_{section}_PAGE_{suffix}_CHAPTER_CSCHAIN_PARA_1"]
                    self.assertNotIn("_EFFECT}", story)
                    self.assertNotIn(" establishes ", story)

    def test_building_layout_registers_services_before_supply_chains(self):
        layout = (MOD / "Text/CSC_QUARTERS_PEDIA.sql").read_text(encoding="utf-8-sig")
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE CivilopediaPageLayoutChapters(PageLayoutId,ChapterId,SortIndex)")
            for statement in re.findall(r"INSERT OR REPLACE INTO CivilopediaPageLayoutChapters\b[^;]+;", layout):
                db.execute(statement)
            chapters = db.execute("""
                SELECT ChapterId, SortIndex FROM CivilopediaPageLayoutChapters
                WHERE PageLayoutId='Building' AND ChapterId IN ('CSCSERVICES','CSCHAIN') ORDER BY SortIndex
            """).fetchall()
        self.assertEqual(chapters, [("CSCSERVICES", 8), ("CSCHAIN", 9)])

    def test_validator_rejects_misplaced_or_missing_mechanics(self):
        loc = effective_text(text_actions(ROOT), set())
        sales, customers = customer_catalogue(ROOT)
        self.assertEqual(validate_civilopedia(loc, sales, customers), [])
        changes = {
            "LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION_PEDIA": loc["LOC_BUILDING_CSC_BAKERS_CAFE_DESCRIPTION"],
            "LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT_PEDIA": "",
            "LOC_PEDIA_PAGE_BUILDING_MARAE_CHAPTER_CSCSERVICES_PARA_1":
                loc["LOC_PEDIA_PAGE_BUILDING_AMPHITHEATER_CHAPTER_CSCSERVICES_PARA_1"],
            "LOC_PEDIA_PAGE_BUILDING_BOLSHOI_THEATRE_CHAPTER_CSCSERVICES_PARA_1":
                loc["LOC_PEDIA_PAGE_BUILDING_BROADWAY_CHAPTER_CSCSERVICES_PARA_1"],
            "LOC_PEDIA_PAGE_BUILDING_ARMORY_CHAPTER_CSCSERVICES_TITLE": "",
            "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_UNIVERSITY_CHAPTER_CSCHAIN_PARA_1":
                loc["LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT_PEDIA"],
        }
        for key, value in changes.items():
            with self.subTest(key=key):
                self.assertTrue(validate_civilopedia({**loc, key: value}, sales, customers))

    def pedia(self):
        lua = LuaRuntime()
        loc = effective_text(text_actions(ROOT), set())
        lua.globals().has = loc.__contains__
        lua.execute("""
            function include() end
            CSC_ServicePresentation = {FilterUIYields = function() end}
            function AddChapter(header, body) return body end
            function GetCurrentPage() return section, page end
            function GetChapterHeader(s, p, c)
                if has("LOC_PEDIA_PAGE_"..p.."_CHAPTER_"..c.."_TITLE") then return "Services" end
            end
            Locale = {HasTextKey = has}
        """)
        lua.execute((MOD / "Lua_UI/Pedia/CivilopediaPage_CSC_QuarterDistricts.lua").read_text(encoding="utf-8-sig"))
        return lua.globals()

    @unittest.skipIf(LuaRuntime is None, "requires Lupa")
    def test_market_keys_stay_flat_for_tooltips_and_share_one_pedia_sale(self):
        ui = self.pedia()
        updates = []
        for quarter in BUILDINGS:
            sql = (MOD / "Data" / f"CSC_Q_{quarter}.sql").read_text(encoding="utf-8-sig")
            statements = [s for s in re.findall(r"UPDATE Buildings\s+SET Description[^;]+;", sql)
                          if "'BUILDING_MARKET'" in s]
            self.assertEqual(len(statements), 1)
            updates.extend(statements)
        with sqlite3.connect(":memory:") as db:
            db.executescript("""
                CREATE TABLE Buildings(BuildingType TEXT, Description TEXT);
                CREATE TABLE BuildingReplaces(CivUniqueBuildingType TEXT, ReplacesBuildingType TEXT);
                INSERT INTO BuildingReplaces VALUES ('BUILDING_SUKIENNICE','BUILDING_MARKET');
                INSERT INTO Buildings VALUES ('BUILDING_MARKET',NULL),('BUILDING_SUKIENNICE',NULL);
            """)
            for order in itertools.permutations(updates):
                for base in (None, "LOC_ORIGINAL", "{LOC_ORIGINAL}{LOC_OTHER_MOD}"):
                    db.execute("UPDATE Buildings SET Description=?", (base,))
                    for statement in order:
                        db.execute(statement)
                    for page, keys in db.execute("SELECT * FROM Buildings"):
                        self.assertNotIn("{{", keys)  # Civ VI renders nested localization keys as blank.
                        self.assertEqual(keys.count("LOC_CSC_"), 3)
                        ui.section, ui.page = "BUILDINGS", page
                        prefix = "" if not base else ("{LOC_ORIGINAL}" if base == "LOC_ORIGINAL" else base) + "[NEWLINE][NEWLINE]"
                        self.assertEqual(ui.AddChapter("LOC_UI_PEDIA_DESCRIPTION", keys),
                                         prefix + "{LOC_CSC_MARKET_EXCHANGES_PEDIA}")

    @unittest.skipIf(LuaRuntime is None, "requires Lupa")
    def test_pedia_hook_preserves_other_text(self):
        ui = self.pedia()
        for section, page, key in [
            ("BUILDINGS", "GRANARY", "LOC_CSC_BAKERS_STAGE_2_EFFECT"),
            ("BUILDINGS", "UNIVERSITY", "LOC_CSC_APOTHECARIES_STAGE_4_UNIVERSITY_EFFECT_APPEND"),
            ("BUILDINGS", "LIGHTHOUSE", "LOC_CSC_TAILORS_STAGE_2_EFFECT"),
            ("BUILDINGS", "TEMPLE", "LOC_CSC_TAILORS_STAGE_3_TEMPLE_EFFECT_APPEND"),
            ("WONDERS", "BROADWAY", "LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT_APPEND"),
            ("BUILDINGS", "CSC_TAILORS_FASHION_HOUSE", "LOC_BUILDING_CSC_TAILORS_FASHION_HOUSE_DESCRIPTION"),
        ]:
            ui.section, ui.page = section, "BUILDING_" + page
            for value in (key, "{LOC_OTHER_DESCRIPTION}[NEWLINE][NEWLINE]{" + key + "}"):
                self.assertEqual(ui.AddChapter("LOC_UI_PEDIA_DESCRIPTION", value), value.replace(key, key + "_PEDIA"))
                self.assertEqual(ui.AddChapter("HISTORY", value), value)
            ui.page = "BUILDING_LIBRARY"
            self.assertEqual(ui.AddChapter("LOC_UI_PEDIA_DESCRIPTION", key), key)
