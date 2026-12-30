"""Verify the pantheon links against CSC's native material requirements."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks.tailors_assertions import _runtime_database


class PantheonTests(unittest.TestCase):
    def test_loads_after_material_requirements(self):
        manifest = json.loads((ROOT / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8"))
        actions = {a["id"]: a for a in manifest["blocks"]["inGameActions"]}
        action = actions["CSC_Pantheons"]
        self.assertEqual(action["type"], "UpdateDatabase")
        self.assertEqual(action["files"], ["Data/CSC_Pantheons.sql"])
        self.assertFalse(action.get("criteria"))
        self.assertGreater(int(action["properties"]["LoadOrder"]),
                           int(actions["CSC_BuildingTransactionProcessor"]["properties"]["LoadOrder"]))

    def test_one_faith_for_either_material_class(self):
        source = _runtime_database()
        if not source.is_file():
            self.skipTest("Requires a CSC gameplay cache")
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as snapshot:
            snapshot.backup(db)
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='CSC_MaterialTransactions'").fetchone():
            self.skipTest("Gameplay cache does not include CSC")
        # Stand-in for the engine's Types trigger, only in the disposable copy.
        db.create_function("Make_Hash", 1, lambda value: int.from_bytes(
            hashlib.sha256(value.encode()).digest()[:7], "big"))
        db.execute("PRAGMA foreign_keys=ON")
        script = (ROOT / "Civ Supply Chains/Data/CSC_Pantheons.sql").read_text(encoding="utf-8-sig")
        db.executescript(script)
        db.executescript(script)
        for quarter in ("BAKERS", "TAILORS", "APOTHECARIES"):
            with self.subTest(quarter=quarter):
                # One attachment and one yield. Separate yields per class could
                # pay twice if a compatibility patch assigns a tile both tags.
                rows = db.execute("""
                    SELECT plot.SubjectRequirementSetId
                    FROM Beliefs b JOIN BeliefModifiers USING (BeliefType)
                    JOIN Modifiers city USING (ModifierId)
                    JOIN ModifierArguments link ON link.ModifierId=city.ModifierId AND link.Name='ModifierId'
                    JOIN Modifiers plot ON plot.ModifierId=link.Value
                    JOIN ModifierArguments y ON y.ModifierId=plot.ModifierId AND y.Name='YieldType'
                    JOIN ModifierArguments n ON n.ModifierId=plot.ModifierId AND n.Name='Amount'
                    WHERE b.BeliefType=? AND b.BeliefClassType='BELIEF_CLASS_PANTHEON'
                      AND city.ModifierType='MODIFIER_ALL_CITIES_ATTACH_MODIFIER'
                      AND city.SubjectRequirementSetId='CITY_FOLLOWS_PANTHEON_REQUIREMENTS'
                      AND plot.ModifierType='MODIFIER_CITY_PLOT_YIELDS_ADJUST_PLOT_YIELD'
                      AND y.Value='YIELD_FAITH' AND CAST(n.Value AS REAL)=1
                """, ("BELIEF_CSC_" + quarter,)).fetchall()
                self.assertEqual(len(rows), 1)
                tags = db.execute("""
                    SELECT s.RequirementSetType, r.RequirementType, r.Inverse, a.Value
                    FROM RequirementSets s JOIN RequirementSetRequirements USING (RequirementSetId)
                    JOIN Requirements r USING (RequirementId)
                    LEFT JOIN RequirementArguments a ON a.RequirementId=r.RequirementId AND a.Name='Tag'
                    WHERE s.RequirementSetId=?
                """, rows[0]).fetchall()
                self.assertCountEqual(tags, [
                    ("REQUIREMENTSET_TEST_ANY", "REQUIREMENT_PLOT_RESOURCE_TAG_MATCHES", 0,
                     f"CLASS_CSC_{quarter}_{kind}") for kind in ("BASE", "SPEC")
                ])
