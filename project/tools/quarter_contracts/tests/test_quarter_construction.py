"""Check native Quarter pricing, shared tooltips and Civilopedia chapters offline."""
import json
from pathlib import Path
import re
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks.design_text import effective_text, game_icons, text_actions

MOD = ROOT / "Civ Supply Chains"
PEDIA = "Text/CSC_QUARTERS_PEDIA.sql"
QUARTERS = ("BAKERS", "TAILORS", "APOTHECARIES")
TYPES = tuple(f"DISTRICT_CSC_{q}_QUARTER" for q in QUARTERS)


def source(path):
    return (MOD / path).read_text(encoding="utf-8-sig")


class QuarterConstructionTests(unittest.TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CivilopediaPageLayoutChapters(PageLayoutId, ChapterId, SortIndex);
            CREATE TABLE CivilopediaPageChapterHeaders(SectionId, PageId, ChapterId, Header);
            CREATE TABLE CivilopediaPageChapterParagraphs(SectionId, PageId, ChapterId, Paragraph, SortIndex);
            CREATE TABLE LocalizedText(Language, Tag PRIMARY KEY, Text);
        """)
        for quarter in QUARTERS:
            row = re.search(r"INSERT OR IGNORE INTO Districts\s*\((.*?)\)\s*VALUES.*?;",
                            source(f"Data/CSC_Q_{quarter}.sql"), re.S)
            db.execute(f"CREATE TABLE IF NOT EXISTS Districts({row[1]})")
            db.execute(row[0])
        db.execute("INSERT INTO Districts(DistrictType) VALUES ('DISTRICT_CAMPUS')")
        for statement in re.findall(r"INSERT OR (?:REPLACE|IGNORE) INTO CivilopediaPage\w+[^;]+;",
                                    source(PEDIA)):
            if "CivilopediaPageLayoutChapters" in statement or "CSCCONSTRUCTION" in statement:
                db.execute(statement)
        db.executescript(source("Text/CSC_QUARTERS_TEXT.sql"))

    def test_native_progression_and_capacity(self):
        rows = self.db.execute("""
            SELECT DistrictType FROM Districts
            WHERE Cost=60 AND CostProgressionModel='COST_PROGRESSION_GAME_PROGRESS'
            AND CostProgressionParam1=250 AND OnePerCity=1 AND RequiresPopulation=1
        """)
        self.assertCountEqual([row[0] for row in rows], TYPES)

    def test_district_tooltips(self):
        actions = text_actions(ROOT)
        for enabled in (set(), {"ModSupport_CL", "ModSupport_LGD", "Monopolies_Mode"}):
            texts = effective_text(actions, enabled)
            tip = texts["LOC_CSC_QUARTER_COST_PROGRESS"]
            self.assertIn("60 to 150 [ICON_Production] Production on Standard speed", tip)
            self.assertIn("[ICON_Gold] Gold and [ICON_Faith] Faith", tip)
            for district in TYPES:
                tag, = self.db.execute("SELECT Description FROM Districts WHERE DistrictType=?", (district,)).fetchone()
                self.assertEqual(texts[tag].count("{LOC_CSC_QUARTER_COST_PROGRESS}"), 1, tag)

    def test_load_order_and_pages(self):
        data = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text())
        actions = data["blocks"]["inGameActions"]
        pedia, = [a for a in actions if PEDIA in a.get("files", [])]
        definitions = next(a for a in actions if a["id"] == "CSC_Q_ALL_Definitions")
        self.assertGreater(int(pedia["properties"]["LoadOrder"]), int(definitions["properties"]["LoadOrder"]))
        pages = self.db.execute("""
            SELECT PageId, body.Text FROM CivilopediaPageChapterParagraphs
            JOIN CivilopediaPageChapterHeaders USING (SectionId, PageId, ChapterId)
            JOIN CivilopediaPageLayoutChapters USING (ChapterId)
            JOIN LocalizedText title ON title.Tag=Header
            JOIN LocalizedText body ON body.Tag=Paragraph
            WHERE SectionId='DISTRICTS' AND PageLayoutId='District' AND ChapterId='CSCCONSTRUCTION'
        """).fetchall()
        self.assertCountEqual([page for page, _ in pages], TYPES)
        framework = (ROOT / "design/supply-chain-framework.md").read_text(encoding="utf-8")
        chapter = framework.split("#### Construction cost", 1)[1].split("####", 1)[0]
        rules = [game_icons(line.strip()[2:]) for line in chapter.splitlines() if line.strip().startswith("* ")]
        for page, body in pages:
            prose = re.sub(r"\[(?:COLOR:[^\]]+|ENDCOLOR|ICON_Bullet)\]", "", body)
            self.assertEqual([line.strip() for line in prose.split("[NEWLINE]")], rules, page)
            self.assertRegex(body, r"\b60\b.*\b105\b.*\b150\b", page)
            self.assertIn("[ICON_Gold] Gold and [ICON_Faith] Faith", body)
            self.assertIn("district slot", body)

    def test_overview_chapters_match_localization(self):
        # Native Simple pages discover their text by layout chapter ID.
        # A renamed chapter can otherwise silently disappear from the game.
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
