"""Unit tests for R39-T033 fictional cloud scenario rubric and comparison."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from example import (
    FICTIONAL_SCENARIOS,
    compare_approaches,
    evaluate_scenario_direct,
    evaluate_scenario_table,
)


class TestCloudScenarioRubric(unittest.TestCase):
    def test_complete_scenario_passes(self) -> None:
        result = evaluate_scenario_direct(FICTIONAL_SCENARIOS[0])
        self.assertEqual(result.status, "PASS")
        self.assertEqual(result.missing_fields, ())
        self.assertTrue(result.control_relevant)

    def test_missing_asset_scenario_fails(self) -> None:
        result = evaluate_scenario_direct(FICTIONAL_SCENARIOS[1])
        self.assertEqual(result.status, "FAIL")
        self.assertEqual(result.missing_fields, ("asset",))

    def test_unrelated_control_flagged_for_review(self) -> None:
        result = evaluate_scenario_direct(FICTIONAL_SCENARIOS[2])
        self.assertEqual(result.status, "REVIEW")
        self.assertEqual(result.missing_fields, ())
        self.assertFalse(result.control_relevant)

    def test_direct_and_table_agree_on_all_three_scenarios(self) -> None:
        comparisons = compare_approaches(FICTIONAL_SCENARIOS)
        self.assertEqual(len(comparisons), 3)
        for row in comparisons:
            self.assertTrue(row["agree"], f"Disagreement on {row}")
        self.assertEqual(
            [row["direct_status"] for row in comparisons],
            ["PASS", "FAIL", "REVIEW"],
        )

    def test_boundary_missing_residual_risk_fails_both_approaches(self) -> None:
        boundary = {
            "id": "boundary_no_residual_risk",
            "asset": "fictional_bucket",
            "threat": "unencrypted_storage_object",
            "control": "enable_kms_encryption",
            "residual_risk": "   ",
        }
        direct = evaluate_scenario_direct(boundary)
        table = evaluate_scenario_table(boundary)
        self.assertEqual(direct.status, "FAIL")
        self.assertEqual(table, "FAIL")
        self.assertEqual(direct.missing_fields, ("residual_risk",))

    def test_boundary_empty_mapping_fails_safely(self) -> None:
        direct = evaluate_scenario_direct({})
        table = evaluate_scenario_table({})
        self.assertEqual(direct.status, "FAIL")
        self.assertEqual(table, "FAIL")
        self.assertEqual(
            direct.missing_fields,
            ("asset", "threat", "control", "residual_risk"),
        )

    def test_cli_fresh_process_unknown_id_exits_nonzero(self) -> None:
        ok_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("scenario_1_complete: direct=PASS table=PASS agree=True", ok_proc.stdout)
        self.assertIn("scenario_2_missing_asset: direct=FAIL table=FAIL agree=True", ok_proc.stdout)
        self.assertIn("scenario_3_unrelated_control: direct=REVIEW table=REVIEW agree=True", ok_proc.stdout)

        err_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py"), "--scenario-id", "does_not_exist"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(err_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
