"""Verify the shared improvement chapter independently of the installed mod stack."""
import json
from pathlib import Path
import sqlite3
import unittest


ROOT = Path(__file__).resolve().parents[4]
MOD = ROOT / "Civ Supply Chains"
PEDIA = "Text/CSC_QUARTERS_PEDIA.sql"


class ImprovementPediaTests(unittest.TestCase):
    def test_chapters_load_after_optional_material_hosts(self):
        manifest = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8"))
        actions = manifest["blocks"]["inGameActions"]
        hosts = next(a for a in actions if a["id"] == "CSC_MaterialTransactions")
        chapter, = [a for a in actions if PEDIA in a.get("files", [])]
        self.assertEqual(chapter["type"], "UpdateDatabase")
        self.assertFalse(chapter.get("criteria"))
        self.assertGreater(int(chapter["properties"]["LoadOrder"]), int(hosts["properties"]["LoadOrder"]))

    def test_only_eligible_suppliers_share_one_chapter(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CivilopediaPageGroups(SectionID,PageGroupId,SortIndex,VisibleIfEmpty,Tooltip,Name);
            CREATE TABLE CivilopediaPageLayouts(PageLayoutId,ScriptTemplate);
            CREATE TABLE CivilopediaPageLayoutChapters(PageLayoutId,ChapterId,SortIndex);
            CREATE TABLE CivilopediaPages(SectionId,PageId,PageGroupId,SortIndex,PageLayoutId,Tooltip,Name);
            CREATE TABLE CivilopediaPageSearchTerms(SectionId,PageId,Term);
            CREATE TABLE CivilopediaPageChapterHeaders(SectionId,PageId,ChapterId,Header);
            CREATE TABLE CivilopediaPageChapterParagraphs(SectionId,PageId,ChapterId,Paragraph,SortIndex);
            CREATE TABLE Resources(ResourceType,Name);
            CREATE TABLE Districts(DistrictType);
            CREATE TABLE Improvements(ImprovementType);
            CREATE TABLE Improvement_ValidResources(ImprovementType,ResourceType);
            CREATE TABLE TypeTags(Type,Tag);
            CREATE TABLE CSC_MaterialTransactions(TransactionId,QuarterKey,MaterialClass);
            CREATE TABLE CSC_MaterialTransactionInputHosts(TransactionId,LegKey,ImprovementType);
            INSERT INTO CSC_MaterialTransactions VALUES
                ('mill','BAKERS','grain'),('loom','TAILORS','fibres'),
                ('herbalist','APOTHECARIES','herbs'),('mason','STONEMASONS','stone');
            INSERT INTO TypeTags VALUES ('wheat','grain'),('flax','fibres'),('aloe','herbs'),('marble','stone');
            INSERT INTO Improvements VALUES ('farm'),('pasture'),('camp'),('optional'),('quarry'),('industry');
            INSERT INTO Improvement_ValidResources VALUES
                ('farm','wheat'),('farm','flax'),('pasture','marble'),('camp','aloe'),
                ('optional','aloe'),('quarry','marble'),('industry','flax');
            INSERT INTO CSC_MaterialTransactionInputHosts VALUES
                ('mill','input','farm'),('loom','input','farm'),('loom','input','pasture'),
                ('herbalist','input','optional'),('mason','input','quarry'),('loom','exact','industry');
        """)
        db.executescript((MOD / PEDIA).read_text(encoding="utf-8-sig"))
        self.assertEqual(db.execute("SELECT SortIndex FROM CivilopediaPageLayoutChapters "
                                    "WHERE PageLayoutId='Improvement' AND ChapterId='CSCHAIN'").fetchall(), [(9,)])
        rows = db.execute("""
            SELECT PageId,Header,Paragraph FROM CivilopediaPageChapterHeaders
            JOIN CivilopediaPageChapterParagraphs USING(SectionId,PageId,ChapterId)
            WHERE SectionId='IMPROVEMENTS' AND ChapterId='CSCHAIN' ORDER BY PageId
        """).fetchall()
        self.assertEqual([r[0] for r in rows], ["farm", "industry", "optional"])
        self.assertEqual(len({r[1:] for r in rows}), 1)
        db.execute("CREATE TABLE LocalizedText(Language,Tag,Text,PRIMARY KEY(Language,Tag))")
        db.executescript((MOD / "Text/CSC_QUARTERS_TEXT.sql").read_text(encoding="utf-8-sig"))
        texts = dict(db.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
        self.assertEqual(texts[rows[0][1]], "Supply Chains")
        body = texts[rows[0][2]]
        for phrase in ("raw material", "resource on the tile", "add value"):
            self.assertIn(phrase, body)
        self.assertNotIn("[NEWLINE]", body)
