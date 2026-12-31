"""Regression probes for defects that still compile as valid SQL."""
import sqlite3
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks import apothecaries_assertions as checks


class OceansTests(unittest.TestCase):
    def test_feature_supply_and_trade_reader(self):
        if not checks._runtime_database().is_file():
            self.skipTest("Set CSC_GAMEPLAY_DATABASE to a Gathering Storm gameplay snapshot")
        for mode in (False, True):
            for gold in (False, True):
                with self.subTest(mode=mode, gold=gold):
                    db = sqlite3.connect(":memory:")
                    try:
                        checks.replay(ROOT, db, mode, gold)
                        checks.check_kelp(ROOT, db, lambda label, a, b: self.assertEqual(a, b, label))
                    finally:
                        db.close()


class ApothecariesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not checks._runtime_database().is_file():
            raise unittest.SkipTest("Set CSC_GAMEPLAY_DATABASE to a Gathering Storm gameplay snapshot")
        cls.db = sqlite3.connect(":memory:")
        cls.addClassCleanup(cls.db.close)
        checks.replay(ROOT, cls.db, True, True)
        cls.design = yaml.safe_load((ROOT / "project/specs/apothecaries/design.yaml").read_text(encoding="utf-8"))

    def setUp(self):
        self.failures = []
        self.db.execute("SAVEPOINT regression")
        self.addCleanup(self.db.execute, "RELEASE regression")
        self.addCleanup(self.db.execute, "ROLLBACK TO regression")

    def expect(self, label, actual, expected):
        if actual != expected:
            self.failures.append(label)

    def test_unmodified_compilation(self):
        checks.check_materials(ROOT, self.db, self.design, self.expect)
        checks.check_economy(self.db, True, True, self.expect)
        self.assertEqual(self.failures, [])

    def test_missing_original_material(self):
        self.db.execute("DELETE FROM TypeTags WHERE Type='RESOURCE_TEA' AND Tag='CLASS_CSC_APOTHECARIES_BASE'")
        checks.check_materials(ROOT, self.db, self.design, self.expect)
        self.assertIn("CLASS_CSC_APOTHECARIES_BASE", self.failures)

    def test_reversed_science_payout(self):
        self.db.execute("""UPDATE CSC_TradeRoutePayouts SET Recipient='DESTINATION'
            WHERE ChannelId='APOTHECARIES_ALCHEMIST' AND YieldType='YIELD_SCIENCE'""")
        checks.check_economy(self.db, True, True, self.expect)
        self.assertIn("APOTHECARIES_ALCHEMIST payouts", self.failures)

    def test_missing_specialty_supply_gate(self):
        self.db.execute("""DELETE FROM RequirementSetRequirements
            WHERE RequirementSetId='REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ'
            AND RequirementId='REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_SPEC'""")
        checks.check_services(self.db, self.expect)
        self.assertIn("PHARMACOLOGIST_SCIENCE missing requirements", self.failures)
