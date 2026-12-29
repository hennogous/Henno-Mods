"""Civilopedia-only Services, with tooltip text kept intact."""
import sqlite3
import unittest
from pathlib import Path

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

MOD = Path(__file__).resolve().parents[4] / "Civ Supply Chains"
CUSTOMERS = {
    "LIGHTHOUSE": "2",
    "TEMPLE": "3_TEMPLE",
    "STAVE_CHURCH": "3_TEMPLE",
    "PRASAT": "3_TEMPLE",
    "AMPHITHEATER": "4_AMPHITHEATER",
    "MARAE": "4_AMPHITHEATER",
    "BOLSHOI_THEATRE": "4_BOLSHOI",
    "BROADWAY": "4_BROADWAY",
    "SYDNEY_OPERA_HOUSE": "4_SYDNEY",
}
MAKERS = ("CSC_TAILORS_TEXTILE_WORKSHOP", "CSC_TAILORS_TAILOR", "CSC_TAILORS_FASHION_HOUSE")


def localized(*extra):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE LocalizedText(Language TEXT,Tag TEXT,Text TEXT,PRIMARY KEY(Language,Tag))")
        for script in ("Text/CSC_QUARTERS_TEXT", "Text/CSC_BAKERS_TEXT", "Text/CSC_TAILORS_TEXT", *extra):
            db.executescript((MOD / (script + ".sql")).read_text(encoding="utf-8-sig"))
        return dict(db.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
    finally:
        db.close()


class BuildingServicesTests(unittest.TestCase):
    def test_description_and_chapter_partition(self):
        for extra in ((), ("Text/CSC_TAILORS_MC_MODE_TEXT", "ModSupport/ModSupport_6T_TEXT")):
            loc = localized(*extra)
            for page in (*MAKERS, *CUSTOMERS):
                with self.subTest(page=page, extra=extra):
                    suffix = "BUILDING_" + page
                    prefix = "LOC_PEDIA_PAGE_" + suffix + "_CHAPTER_CSCSERVICES_"
                    self.assertEqual(loc[prefix + "TITLE"], "Services")
                    body = loc[prefix + "PARA_1"]
                    unlock, descriptions = body.split("[NEWLINE]", 1)
                    self.assertRegex(unlock, r"^At .+:$")
                    services = descriptions.split("[NEWLINE][NEWLINE]")
                    self.assertEqual(len(services), 4 if page == MAKERS[2] else 1)
                    self.assertNotIn("[ICON_BULLET]", body)
                    self.assertTrue(all(line and line == line.strip() and "[NEWLINE]" not in line
                                        for line in services))
                    if "STAGE_3_UNLOCK" in body:
                        self.assertEqual(loc["LOC_CSC_TAILORS_STAGE_3_UNLOCK_NAME"],
                                         "Patronage" if extra else "Divine Right")
                    if page in MAKERS:
                        tag = "LOC_" + suffix + "_DESCRIPTION"
                        if page != MAKERS[1]:
                            self.assertEqual("Industry" in loc[tag + "_PEDIA"], bool(extra))
                    else:
                        tag = "LOC_CSC_TAILORS_STAGE_" + CUSTOMERS[page] + "_EFFECT"
                        if page != "LIGHTHOUSE":
                            self.assertEqual(loc[tag + "_APPEND_PEDIA"], "[NEWLINE][NEWLINE]" + loc[tag + "_PEDIA"])
                    # All and only the original Service clauses move to the new chapter.
                    before = loc[tag].split("[NEWLINE]")
                    jobs = [line for line in before if " establishes " in line]
                    self.assertEqual(len(jobs), len(services))
                    for original, service in zip(jobs, services):
                        self.assertEqual(original.split(", ", 1)[-1].lower() if original.startswith("At ")
                                         else original.lower(), service.lower())
                    regular = [line for line in before if line and line not in jobs and not line.startswith("At ")]
                    self.assertEqual(loc[tag + "_PEDIA"].split("[NEWLINE]"), regular)
                    section = "WONDERS" if CUSTOMERS.get(page) in ("4_BOLSHOI","4_BROADWAY","4_SYDNEY") else "BUILDINGS"
                    story = loc[f"LOC_PEDIA_{section}_PAGE_{suffix}_CHAPTER_CSCHAIN_PARA_1"]
                    self.assertNotIn("_EFFECT}", story)
                    self.assertNotIn(" establishes ", story)
            self.assertNotIn("LOC_PEDIA_PAGE_BUILDING_MARKET_CHAPTER_CSCSERVICES_TITLE", loc)

    @unittest.skipIf(LuaRuntime is None, "requires Lupa")
    def test_pedia_hook_preserves_other_text(self):
        lua = LuaRuntime()
        loc = localized()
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
        ui = lua.globals()
        for section, page, key in [
            ("BUILDINGS", "LIGHTHOUSE", "LOC_CSC_TAILORS_STAGE_2_EFFECT"),
            ("BUILDINGS", "TEMPLE", "LOC_CSC_TAILORS_STAGE_3_TEMPLE_EFFECT_APPEND"),
            ("WONDERS", "BROADWAY", "LOC_CSC_TAILORS_STAGE_4_BROADWAY_EFFECT_APPEND"),
            ("BUILDINGS", MAKERS[2], "LOC_BUILDING_CSC_TAILORS_FASHION_HOUSE_DESCRIPTION"),
        ]:
            ui.section, ui.page = section, "BUILDING_" + page
            for value in (key, "{LOC_OTHER_DESCRIPTION}[NEWLINE][NEWLINE]{" + key + "}"):
                self.assertEqual(ui.AddChapter("LOC_UI_PEDIA_DESCRIPTION", value), value.replace(key, key + "_PEDIA"))
                self.assertEqual(ui.AddChapter("HISTORY", value), value)
            ui.page = "BUILDING_MARKET"
            self.assertEqual(ui.AddChapter("LOC_UI_PEDIA_DESCRIPTION", key), key)
