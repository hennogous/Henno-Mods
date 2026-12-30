"""Negative controls for the same checks that run on both research trees."""
import sqlite3
import unittest

import yaml

import validate as v


class ContractTests(unittest.TestCase):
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

    def test_policy_checks_rounded_steps(self):
        self.rejects("policies", """UPDATE ModifierArguments SET Value=2 WHERE Name='Amount'
            AND ModifierId LIKE '%TAILORS_RIVER%NEIGHBOR_2'""", "CLOTH_HALLS extra yields")

    def test_grand_eras_does_not_use_standard_boost(self):
        self.rejects("boosts", """UPDATE Boosts SET NumItems=1
            WHERE TechnologyType='TECH_6T_SPINNING_WHEEL'""", "SPINNING_WHEEL")

    def test_li_follows_pharmacologist(self):
        self.rejects("great-people", """UPDATE ModifierArguments SET Value='TECH_CHEMISTRY'
            WHERE ModifierId='MOD_CSC_GP_LI_EUREKA'""", "LI_EUREKA")

    def test_moments_score_per_type(self):
        self.rejects("historic-moments", """UPDATE Moments SET EraScore=2
            WHERE MomentType='MOMENT_CSC_THRIVING_APOTHECARIES'""", "Era Score")

    def test_design_review_boundary(self):
        md = v.read(v.ROOT / "design/gameplay/great-people.md")
        self.assertNotEqual(v.digest(md), v.digest(md.replace("200 Gold", "250 Gold")))
        self.assertEqual(v.digest(md), v.digest(md + "\nAdditional portrait credit."))


if __name__ == "__main__":
    unittest.main()
