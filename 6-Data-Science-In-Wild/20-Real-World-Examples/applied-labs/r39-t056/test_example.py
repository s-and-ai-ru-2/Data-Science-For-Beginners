"""Unit tests for the R39-T056 security-scenario rubric checker."""

import os
import sys
import unittest

# Allow `python3 -m unittest discover ...` to import example.py cleanly.
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from example import (  # noqa: E402
    SCENARIOS,
    check_baseline,
    check_scenario,
    has_missing_fields,
)


class TestSecurityScenarioRubric(unittest.TestCase):
    """Verify rubric outcomes, baseline-to-refactored equivalence, and failures."""

    def test_expected_outcomes_for_three_fixtures(self):
        """Check all three rubric outcomes: pass, fail, and review."""
        expected = ["pass", "fail", "review"]
        actual = [check_scenario(scenario) for scenario in SCENARIOS]
        self.assertEqual(actual, expected)

    def test_baseline_equals_refactored_on_all_fixtures(self):
        """Prove check_baseline() and check_scenario() match on every fixture."""
        for scenario in SCENARIOS:
            with self.subTest(name=scenario["name"]):
                self.assertEqual(
                    check_baseline(scenario),
                    check_scenario(scenario),
                )

    def test_has_missing_fields_and_boundary_equivalence(self):
        """Verify extracted helper behavior and boundary cases."""
        # Complete fixture has no missing fields.
        self.assertFalse(has_missing_fields(SCENARIOS[0]))
        # Blank asset fixture triggers missing-field detection.
        self.assertTrue(has_missing_fields(SCENARIOS[1]))

        boundary_cases = [
            # Whitespace-only asset should fail.
            {
                "asset": "   ",
                "threat": "unauthorized_pii_access",
                "control": "role_based_access_control",
                "residual_risk": "Low risk.",
            },
            # Missing residual_risk key should fail.
            {
                "asset": "model_registry",
                "threat": "training_data_poisoning",
                "control": "signed_data_manifest",
            },
            # Unknown threat with non-empty fields should be flagged for review.
            {
                "asset": "edge_gateway",
                "threat": "unlisted_threat",
                "control": "rate_limiting_and_quotas",
                "residual_risk": "Needs manual triage.",
            },
        ]
        for case in boundary_cases:
            self.assertEqual(check_baseline(case), check_scenario(case))

    def test_deliberate_wrong_expectation_fails(self):
        """Prove that asserting a wrong outcome makes a test assertion fail."""
        # SCENARIOS[0] actually returns "pass", so expecting "fail" must fail.
        with self.assertRaises(AssertionError):
            self.assertEqual(check_scenario(SCENARIOS[0]), "fail")


if __name__ == "__main__":
    unittest.main()
