from __future__ import annotations

import importlib.util
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "validate_phase.py"
SPEC = importlib.util.spec_from_file_location("validate_phase", SCRIPT)
assert SPEC and SPEC.loader
PHASES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PHASES)

ASSERTIONS_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "quarter_checks"
    / "tailors_assertions.py"
)
ASSERTIONS_SPEC = importlib.util.spec_from_file_location(
    "tailors_assertions", ASSERTIONS_SCRIPT
)
assert ASSERTIONS_SPEC and ASSERTIONS_SPEC.loader
ASSERTIONS = importlib.util.module_from_spec(ASSERTIONS_SPEC)
ASSERTIONS_SPEC.loader.exec_module(ASSERTIONS)


class SqlBoundaryTests(unittest.TestCase):
    def test_complete_sql_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "complete.sql"
            path.write_text("INSERT INTO T (A) VALUES (1);\n", encoding="utf-8")
            self.assertEqual(PHASES.validate_statement_boundaries(path), [])

    def test_truncated_sql_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "truncated.sql"
            path.write_text("INSERT INTO T (A) VALUES (1", encoding="utf-8")
            failures = PHASES.validate_statement_boundaries(path)
            self.assertTrue(any("complete SQLite statement" in item for item in failures))


class ModBuddyWiringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.wiring = {
            "actions": {
                "core": {
                    "id": "CSC_Q_TAILORS",
                    "type": "UpdateDatabase",
                    "file": "Data/CSC_Q_TAILORS.sql",
                    "load_order": 100,
                    "criteria": [],
                }
            }
        }

    def test_exact_action_wiring_is_accepted(self) -> None:
        actions = {
            "blocks": {
                "inGameActions": [
                    {
                        "id": "CSC_Q_TAILORS",
                        "type": "UpdateDatabase",
                        "properties": {"LoadOrder": "100"},
                        "files": ["Data/CSC_Q_TAILORS.sql"],
                    }
                ]
            }
        }
        self.assertEqual(
            PHASES.validate_action_wiring(actions, self.wiring, {"core"}), []
        )

    def test_wrong_action_type_and_criteria_are_rejected(self) -> None:
        actions = {
            "blocks": {
                "inGameActions": [
                    {
                        "id": "CSC_Q_TAILORS",
                        "type": "UpdateText",
                        "properties": {"LoadOrder": "100"},
                        "criteria": ["Monopolies_Mode"],
                        "files": ["Data/CSC_Q_TAILORS.sql"],
                    }
                ]
            }
        }
        failures = PHASES.validate_action_wiring(actions, self.wiring, {"core"})
        self.assertTrue(any("action type" in item for item in failures))
        self.assertTrue(any("criteria" in item for item in failures))

    def test_unrequired_future_output_is_ignored(self) -> None:
        self.assertEqual(
            PHASES.validate_action_wiring(
                {"blocks": {"inGameActions": []}}, self.wiring, set()
            ),
            [],
        )

    def test_replace_ui_script_uses_lua_replace_and_context(self) -> None:
        actions = {
            "blocks": {
                "inGameActions": [
                    {
                        "id": "CSC_WonderServicePlotTooltip_Base",
                        "type": "ReplaceUIScript",
                        "properties": {
                            "LoadOrder": "504",
                            "LuaContext": "PlotToolTip",
                            "LuaReplace": "Lua_UI/WonderServices/CSC_WonderServicePlotTooltip_Base.lua",
                        },
                        "criteria": ["NoSimpleUIAdjustmentsMod"],
                    }
                ]
            }
        }
        wiring = {
            "actions": {
                "wonder_tooltip": {
                    "id": "CSC_WonderServicePlotTooltip_Base",
                    "type": "ReplaceUIScript",
                    "file": "Lua_UI/WonderServices/CSC_WonderServicePlotTooltip_Base.lua",
                    "lua_context": "PlotToolTip",
                    "load_order": 504,
                    "criteria": ["NoSimpleUIAdjustmentsMod"],
                }
            }
        }
        self.assertEqual(
            PHASES.validate_action_wiring(actions, wiring, {"wonder_tooltip"}), []
        )

    def test_inverse_mod_criterion_is_validated(self) -> None:
        actions = {
            "blocks": {
                "actionCriteria": [
                    {
                        "tag": "Criteria",
                        "attributes": {"id": "NoSimpleUIAdjustmentsMod"},
                        "children": [
                            {
                                "tag": "ModInUse",
                                "attributes": {"inverse": "1"},
                                "text": "805cc499-c534-4e0a-bdce-32fb3c53ba38",
                            }
                        ],
                    }
                ]
            }
        }
        wiring = {
            "criteria_contracts": {
                "NoSimpleUIAdjustmentsMod": {
                    "kind": "ModInUse",
                    "value": "805cc499-c534-4e0a-bdce-32fb3c53ba38",
                    "inverse": True,
                }
            },
            "actions": {
                "wonder_tooltip": {
                    "criteria": ["NoSimpleUIAdjustmentsMod"],
                }
            },
        }
        self.assertEqual(
            PHASES.validate_action_criteria_wiring(
                actions, wiring, {"wonder_tooltip"}
            ),
            [],
        )

        actions["blocks"]["actionCriteria"][0]["children"][0]["attributes"] = {}
        failures = PHASES.validate_action_criteria_wiring(
            actions, wiring, {"wonder_tooltip"}
        )
        self.assertTrue(any("inverse is False" in item for item in failures))


class HistoricalContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.implementation = PHASES.CONTRACTS.load_yaml(
            PHASES.SPEC_ROOT / "apothecaries/implementation.yaml"
        )

    def validate_with_edit(self, page, change, phase="stage4"):
        # Change only a local copy of the generated rows. This exercises the
        # same page discovery as handoff, even when a whole chapter is absent.
        original = PHASES.check_history_rows
        def mutate(rows, pages, scope):
            group = "DISTRICTS" if page.startswith("DISTRICT_") else "BUILDINGS"
            prefix = f"LOC_PEDIA_{group}_PAGE_{page}_CHAPTER_HISTORY_"
            change(rows, prefix)
            return original(rows, pages, scope)
        with patch.object(PHASES, "check_history_rows", mutate):
            return PHASES.validate_history(self.implementation, phase)

    def test_published_pages_and_variants(self):
        for quarter in ("tailors", "apothecaries"):
            with self.subTest(quarter=quarter):
                implementation = PHASES.CONTRACTS.load_yaml(
                    PHASES.SPEC_ROOT / quarter / "implementation.yaml"
                )
                self.assertEqual(PHASES.validate_history(implementation, "localization_and_integration"), [])

    def test_missing_quarter_paragraph_fails_at_foundation(self):
        errors = self.validate_with_edit("DISTRICT_CSC_APOTHECARIES_QUARTER",
            lambda rows, prefix: rows.pop(prefix + "PARA_2"), "foundation")
        self.assertTrue(any("missing" in error and "PARA_2" in error for error in errors))

    def test_producer_and_service_stubs_are_rejected(self):
        for name in ("HERBALIST", "APOTHECARY", "ALCHEMIST", "STAGE_2_SERVICE", "STAGE_3_SERVICE", "STAGE_4_SERVICE"):
            with self.subTest(name=name):
                errors = self.validate_with_edit("BUILDING_CSC_APOTHECARIES_" + name,
                    lambda rows, prefix: rows.update({prefix + "PARA_1": "A short historical note."}))
                self.assertTrue(any("4 words" in error and name in error for error in errors))

    def test_later_producer_is_only_required_from_its_phase(self):
        def remove(rows, prefix):
            rows.pop(prefix + "PARA_3")
        page = "BUILDING_CSC_APOTHECARIES_ALCHEMIST"
        self.assertEqual(self.validate_with_edit(page, remove, "stage3"), [])
        self.assertTrue(any("PARA_3" in e for e in self.validate_with_edit(page, remove)))

    def test_duplicate_paragraph_cannot_fill_a_slot(self):
        def copy(rows, prefix):
            rows[prefix + "PARA_2"] = rows[prefix + "PARA_1"]
        errors = self.validate_with_edit("BUILDING_CSC_APOTHECARIES_HERBALIST", copy)
        self.assertTrue(any("duplicates" in e for e in errors))

    def test_individually_long_enough_paragraphs_can_still_fall_short(self):
        def trim(rows, prefix):
            for i in (1, 2):
                key = prefix + f"PARA_{i}"
                rows[key] = " ".join(rows[key].split()[:65])
        errors = self.validate_with_edit("DISTRICT_CSC_APOTHECARIES_QUARTER", trim)
        self.assertTrue(any("expected at least 150" in e for e in errors))


class TailorsPhaseContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.implementation = PHASES.CONTRACTS.load_yaml(
            PHASES.SPEC_ROOT / "tailors" / "implementation.yaml"
        )

    def test_each_phase_has_exact_assertion_requirement_coverage(self) -> None:
        for phase in self.implementation["phases"]:
            phase_id = phase["id"]
            declared = {item["id"] for item in phase["requirements"]}
            with self.subTest(phase=phase_id):
                self.assertEqual(ASSERTIONS.REQUIREMENTS_BY_PHASE[phase_id], declared)

    def test_each_phase_declares_required_validation_layers(self) -> None:
        for phase_id, contract in self.implementation["phase_validation"].items():
            with self.subTest(phase=phase_id):
                self.assertIn("contract", contract["required_suites"])
                self.assertIn("output_completeness", contract["required_suites"])
                self.assertIn("semantic_rows", contract["required_suites"])

    def test_future_red_semantic_sentinel_blocks_premature_handoff(self) -> None:
        # Compatibility now has executable assertions. Simulate an uncovered
        # phase without tying this regression to a specific implementation date.
        covered = ASSERTIONS.IMPLEMENTED_ASSERTION_PHASES - {"compatibility"}
        with patch.object(ASSERTIONS, "IMPLEMENTED_ASSERTION_PHASES", covered):
            failures = ASSERTIONS.validate_phase_assertions(
                PHASES.ROOT, "compatibility", self.implementation
            )
        self.assertTrue(any("still red" in item for item in failures))

    def test_stage3_semantics_do_not_require_blocked_stage4_wonder_types(self) -> None:
        failures = ASSERTIONS.validate_phase_assertions(
            PHASES.ROOT, "stage3", self.implementation
        )
        self.assertFalse(
            any("BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI" in item for item in failures)
        )

    def test_dockmaster_mcuis_strings_reject_a_second_sign(self) -> None:
        source = (
            PHASES.ROOT / "project/localization/CSC_TAILORS_TEXT.md"
        ).read_text(encoding="utf-8")
        self.assertEqual(ASSERTIONS._validate_dockmaster_mcuis_signs(source), [])
        stage2_heading = "## LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION\n"
        heading_at = source.index(stage2_heading)
        amount_at = source.index("{1_TotalAmount}%", heading_at)
        broken = (
            source[:amount_at]
            + "+{1_TotalAmount}%"
            + source[amount_at + len("{1_TotalAmount}%"):]
        )
        failures = ASSERTIONS._validate_dockmaster_mcuis_signs(broken)
        self.assertTrue(any("dynamically signs amounts" in item for item in failures))

    def test_tailor_description_rejects_engine_rendered_stats(self) -> None:
        assertions_source = ASSERTIONS_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("[ICON_Citizen] Citizen slot", assertions_source)
        self.assertIn("[ICON_Amenities] Amenity to the city", assertions_source)
        self.assertIn("repeats engine-rendered building stats", assertions_source)

    def test_tailors_icon_binding_check_is_exact(self) -> None:
        self.assertEqual(
            ASSERTIONS._validate_tailors_icon_bindings(
                PHASES.ROOT,
                (
                    ("ICON_DISTRICT_CSC_TAILORS_QUARTER", 0),
                    ("ICON_DISTRICT_CSC_TAILORS_QUARTER_FOW", 1),
                    ("ICON_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP", 4),
                    ("ICON_BUILDING_CSC_TAILORS_TAILOR", 5),
                    ("ICON_BUILDING_CSC_TAILORS_STAGE_2_SERVICE", 8),
                    ("ICON_BUILDING_CSC_TAILORS_STAGE_3_SERVICE", 9),
                ),
            ),
            [],
        )
        failures = ASSERTIONS._validate_tailors_icon_bindings(
            PHASES.ROOT,
            (("ICON_BUILDING_CSC_TAILORS_TAILOR", 6),),
        )
        self.assertTrue(any("index 6" in item for item in failures))

    def test_physical_art_is_checked_separately_from_gameplay_outputs(self) -> None:
        phase = next(
            phase
            for phase in self.implementation["phases"]
            if phase["id"] == "materials_and_stage2"
        )
        dockmaster = next(item for item in phase["requirements"] if item["id"] == "I.DOCKMASTER")
        self.assertIn("art.properties.D.ART.STAGE2.LIGHTHOUSE", dockmaster["design_refs"])
        # Gameplay owns the source-property gate; geometry and art production
        # remain separate under the current CSC architecture.
        self.assertIn("GP.ART.PROPERTY_BRIDGE", dockmaster["gameplay_patterns"])
        self.assertNotIn("art_property_lua", dockmaster["outputs"])
        self.assertNotIn("art_property_lua", self.implementation["planned_outputs"])
        self.assertTrue(
            any("CSC owns the source-property modifier" in assertion for assertion in dockmaster["static_assertions"])
        )

    def test_suk_yield_tooltip_uses_registry_without_quarter_hardcodes(self) -> None:
        source = (
            PHASES.ROOT / "Civ Supply Chains/UI/Common/Additions/Suk_YieldTT.lua"
        ).read_text(encoding="utf-8")
        self.assertIn("GameInfo.CSC_TradeRouteYieldPresentation()", source)
        self.assertIn("row.PropertyName", source)
        self.assertNotIn("CSC_BAKERS_IMPORT_CONSUMER_ROUTE", source)
        self.assertNotIn("CSC_TAILORS_IMPORT_TAILOR_ROUTE", source)

        modsupport = (
            PHASES.ROOT / "Civ Supply Chains/ModSupport/ModSupport_SUIA.sql"
        ).read_text(encoding="utf-8")
        self.assertIn("CREATE TABLE IF NOT EXISTS CSC_TradeRouteYieldPresentation", modsupport)
        for relative in (
            "Civ Supply Chains/Data/CSC_Q_ALL_Common.sql",
            "Civ Supply Chains/Data/CSC_Q_BAKERS.sql",
            "Civ Supply Chains/Data/CSC_Q_TAILORS.sql",
        ):
            self.assertNotIn(
                "CSC_TradeRouteYieldPresentation",
                (PHASES.ROOT / relative).read_text(encoding="utf-8"),
            )

    def test_physical_art_is_not_an_implementation_contract_output(self) -> None:
        forbidden = {
            "buildings_artdef",
            "landmarks_artdef",
            "strategic_view_artdef",
            "property_ranges_artdef",
            "tilebase_xlp",
        }
        self.assertTrue(forbidden.isdisjoint(self.implementation["planned_outputs"]))
        declared = {
            output
            for phase in self.implementation["phases"]
            for requirement in phase["requirements"]
            for output in requirement["outputs"]
        }
        self.assertTrue(forbidden.isdisjoint(declared))

    def test_blocked_phase_cannot_be_validated_as_implementation(self) -> None:
        result = PHASES.validate_phase(
            "tailors", "compatibility", handoff=False, run_commands=False
        )
        self.assertTrue(any("gate status" in item for item in result.errors))


if __name__ == "__main__":
    unittest.main()
