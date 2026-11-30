"""Tests for R39-T051: Security-scenario rubric — boundary-case lesson extension.

Covers:
  - Normal case: a complete scenario passes validation.
  - Boundary cases: smallest valid scenario; each field individually empty.
  - Failure case: missing asset triggers an error.
  - Flag case: unrelated control is flagged for review.
  - Deliberate wrong-result case: intentionally corrupted scenario must fail.
"""

import unittest
from example import (
    validate_scenario,
    validate_scenarios,
    COMPLETE_SCENARIO,
    MISSING_ASSET_SCENARIO,
    UNRELATED_CONTROL_SCENARIO,
)


class TestCompleteScenario(unittest.TestCase):
    """A complete, well-formed scenario should pass."""

    def test_passes(self):
        result = validate_scenario(COMPLETE_SCENARIO)
        self.assertTrue(result["passed"])
        self.assertEqual(result["errors"], [])

    def test_no_flags_when_control_related(self):
        result = validate_scenario(COMPLETE_SCENARIO)
        self.assertEqual(result["flags"], [])


class TestMissingAssetScenario(unittest.TestCase):
    """A scenario without an asset must fail."""

    def test_fails(self):
        result = validate_scenario(MISSING_ASSET_SCENARIO)
        self.assertFalse(result["passed"])

    def test_error_mentions_asset(self):
        result = validate_scenario(MISSING_ASSET_SCENARIO)
        self.assertTrue(
            any("asset" in e.lower() for e in result["errors"]),
            "Expected an error mentioning 'asset'",
        )


class TestUnrelatedControlScenario(unittest.TestCase):
    """A control unrelated to its threat should be flagged for review."""

    def test_flagged(self):
        result = validate_scenario(UNRELATED_CONTROL_SCENARIO)
        self.assertTrue(len(result["flags"]) > 0)

    def test_flag_mentions_review(self):
        result = validate_scenario(UNRELATED_CONTROL_SCENARIO)
        self.assertTrue(
            any("review" in f.lower() for f in result["flags"]),
            "Expected a flag mentioning 'review'",
        )


class TestBoundaryCases(unittest.TestCase):
    """Smallest valid and boundary-invalid scenarios."""

    def test_smallest_valid(self):
        """Single-word values in all four fields — should pass."""
        scenario = {
            "asset": "server",
            "threat": "server crash",
            "control": "server redundancy",
            "residual_risk": "partial",
        }
        result = validate_scenario(scenario)
        self.assertTrue(result["passed"])

    def test_whitespace_only_field_treated_as_empty(self):
        scenario = {
            "asset": "   ",
            "threat": "data loss",
            "control": "backup",
            "residual_risk": "low",
        }
        result = validate_scenario(scenario)
        self.assertFalse(result["passed"])

    def test_each_field_individually_missing(self):
        """Removing each required field one at a time must cause failure."""
        base = {
            "asset": "database",
            "threat": "database injection",
            "control": "database parameterized queries",
            "residual_risk": "minor",
        }
        for field in ["asset", "threat", "control", "residual_risk"]:
            with self.subTest(field=field):
                broken = dict(base)
                broken[field] = ""
                result = validate_scenario(broken)
                self.assertFalse(
                    result["passed"],
                    f"Should fail when '{field}' is empty",
                )


class TestBatchValidation(unittest.TestCase):
    """validate_scenarios processes a list."""

    def test_mixed_batch(self):
        results = validate_scenarios([
            COMPLETE_SCENARIO,
            MISSING_ASSET_SCENARIO,
        ])
        self.assertEqual(len(results), 2)
        self.assertTrue(results[0]["passed"])
        self.assertFalse(results[1]["passed"])


class TestDeliberateWrongResult(unittest.TestCase):
    """A deliberately wrong result must make the test fail.

    This test verifies that the rubric actually catches problems — if
    validate_scenario were to always return passed=True, this would fail.
    """

    def test_known_bad_scenario_does_not_pass(self):
        bad = {"asset": "", "threat": "", "control": "", "residual_risk": ""}
        result = validate_scenario(bad)
        self.assertFalse(
            result["passed"],
            "A completely empty scenario must NOT pass validation",
        )


if __name__ == "__main__":
    unittest.main()
