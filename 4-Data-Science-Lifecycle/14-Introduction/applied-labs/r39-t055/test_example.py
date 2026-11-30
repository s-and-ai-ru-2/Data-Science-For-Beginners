"""Tests for R39-T055: Security-scenario rubric — offline service adapter.

Covers:
  - Complete scenario passes via the LocalRiskAssessor.
  - Missing-asset scenario fails.
  - Unrelated control is flagged for review.
  - Interface: LocalRiskAssessor is a valid RiskAssessor.
  - Boundary: smallest valid, whitespace-only fields.
  - Deliberate wrong result makes the test fail.
"""

import unittest
from example import (
    RiskAssessor,
    LocalRiskAssessor,
    validate_scenarios,
    COMPLETE_SCENARIO,
    MISSING_ASSET_SCENARIO,
    UNRELATED_CONTROL_SCENARIO,
)


class TestLocalAdapterInterface(unittest.TestCase):
    """LocalRiskAssessor implements the RiskAssessor interface."""

    def test_is_subclass(self):
        self.assertTrue(issubclass(LocalRiskAssessor, RiskAssessor))

    def test_instance(self):
        assessor = LocalRiskAssessor()
        self.assertIsInstance(assessor, RiskAssessor)


class TestCompleteScenario(unittest.TestCase):
    """A complete, well-formed scenario should pass."""

    def setUp(self):
        self.assessor = LocalRiskAssessor()

    def test_passes(self):
        result = self.assessor.assess(COMPLETE_SCENARIO)
        self.assertTrue(result["complete"])
        self.assertEqual(result["issues"], [])

    def test_no_flags(self):
        result = self.assessor.assess(COMPLETE_SCENARIO)
        self.assertEqual(result["flags"], [])


class TestMissingAssetScenario(unittest.TestCase):
    """A scenario without an asset must fail."""

    def setUp(self):
        self.assessor = LocalRiskAssessor()

    def test_fails(self):
        result = self.assessor.assess(MISSING_ASSET_SCENARIO)
        self.assertFalse(result["complete"])

    def test_issue_mentions_asset(self):
        result = self.assessor.assess(MISSING_ASSET_SCENARIO)
        self.assertTrue(
            any("asset" in i.lower() for i in result["issues"])
        )


class TestUnrelatedControlScenario(unittest.TestCase):
    """An unrelated control is flagged for human review."""

    def setUp(self):
        self.assessor = LocalRiskAssessor()

    def test_flagged(self):
        result = self.assessor.assess(UNRELATED_CONTROL_SCENARIO)
        self.assertTrue(len(result["flags"]) > 0)

    def test_flag_mentions_review(self):
        result = self.assessor.assess(UNRELATED_CONTROL_SCENARIO)
        self.assertTrue(
            any("review" in f.lower() for f in result["flags"])
        )


class TestBoundaryCases(unittest.TestCase):
    """Smallest valid and boundary-invalid scenarios."""

    def setUp(self):
        self.assessor = LocalRiskAssessor()

    def test_smallest_valid(self):
        scenario = {
            "asset": "model",
            "threat": "model theft",
            "control": "model encryption",
            "residual_risk": "partial",
        }
        result = self.assessor.assess(scenario)
        self.assertTrue(result["complete"])

    def test_whitespace_only_treated_as_empty(self):
        scenario = {
            "asset": "   ",
            "threat": "data loss",
            "control": "backup",
            "residual_risk": "low",
        }
        result = self.assessor.assess(scenario)
        self.assertFalse(result["complete"])

    def test_each_field_missing(self):
        base = {
            "asset": "pipeline",
            "threat": "pipeline compromise",
            "control": "pipeline monitoring",
            "residual_risk": "minor",
        }
        for field in ["asset", "threat", "control", "residual_risk"]:
            with self.subTest(field=field):
                broken = dict(base)
                broken[field] = ""
                result = self.assessor.assess(broken)
                self.assertFalse(result["complete"])


class TestBatchValidation(unittest.TestCase):
    """validate_scenarios processes a list."""

    def test_mixed_batch(self):
        assessor = LocalRiskAssessor()
        results = validate_scenarios(assessor, [
            COMPLETE_SCENARIO,
            MISSING_ASSET_SCENARIO,
        ])
        self.assertEqual(len(results), 2)
        self.assertTrue(results[0]["complete"])
        self.assertFalse(results[1]["complete"])


class TestDeliberateWrongResult(unittest.TestCase):
    """A deliberately wrong result must make the test fail."""

    def test_all_empty_does_not_pass(self):
        assessor = LocalRiskAssessor()
        bad = {"asset": "", "threat": "", "control": "", "residual_risk": ""}
        result = assessor.assess(bad)
        self.assertFalse(result["complete"])

    def test_known_good_not_reported_bad(self):
        assessor = LocalRiskAssessor()
        result = assessor.assess(COMPLETE_SCENARIO)
        self.assertTrue(result["complete"])


if __name__ == "__main__":
    unittest.main()
