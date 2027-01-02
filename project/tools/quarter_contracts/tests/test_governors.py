"""Regressions for missing Quarter declarations in otherwise valid phase outputs."""
from pathlib import Path
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project/tools/quarter_contracts"))
from quarter_checks import governors


class GovernorContracts(unittest.TestCase):
    def setUp(self):
        self.contract = yaml.safe_load((ROOT / "project/specs/tailors/implementation.yaml").read_text(
            encoding="utf-8-sig"))

    def test_both_purchase_stages_are_required_before_authoring(self):
        phase = next(p for p in self.contract["phases"] if p["id"] == "stage4")
        phase["requirements"] = [r for r in phase["requirements"] if r["id"] != "I.PUTTING_OUT_SPECIALTY"]
        self.assertIn("stage4: missing GP.GOVERNOR.PUTTING_OUT_SYSTEM requirement",
                      list(governors.contract_errors(self.contract)))
        self.assertEqual(list(governors.phase_errors(Path(), {}, "foundation")), [])

    def check_mutation(self, phase, output, old, new, diagnostic):
        def errors():
            return list(governors.phase_errors(ROOT, self.contract, phase))
        self.assertEqual(errors(), [])
        paths = self.contract["planned_outputs"]
        source = (ROOT / paths[output]).read_text(encoding="utf-8-sig")
        self.assertIn(old, source)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "changed"
            path.write_text(source.replace(old, new), encoding="utf-8")
            paths[output] = str(path)
            failures = errors()
            self.assertTrue(any(diagnostic in message for message in failures), failures)

    def test_liang_missing_improvement_payment(self):
        self.check_mutation("materials_and_stage2", "gold", "'RETURN_GOLD_ORDINARY'",
                            "'UNRELATED'", "Putting-Out System")

    def test_magnus_missing_export(self):
        self.check_mutation("stage3", "gold", "'TAILORS_TEXTILES'", "'OTHER'", "Wholesale Trade")

    def test_reyna_detached_points(self):
        points = self.contract["mechanism_bindings"]["governor_promotions"]["regional_points"]
        self.check_mutation("stage3", "core", points, "OTHER", "Regional Markets")

    def test_reyna_customer_test_must_be_removable(self):
        self.check_mutation("stage3", "core", "REQ_CSC_TAILORS_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER",
                            "RENAMED", "missing removable customer")

    def test_pingala_missing_goods_label(self):
        self.check_mutation("stage4", "exhibit_names_source", "## LOC_CSC_EXHIBIT_TAILORS",
                            "## LOC_CSC_EXHIBIT_OTHER", "Great Exhibitions")
