"""Unit tests for 5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t044/example.py."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class TestLowCodeRubricChecker(unittest.TestCase):
    """Normal, boundary, failure, and intermediate-state invariant tests."""

    def test_three_canonical_scenarios_yield_pass_fail_flag(self) -> None:
        result = example.evaluate_scenarios()
        self.assertEqual(result["summary"]["statuses"], ["PASS", "FAIL", "FLAG_FOR_REVIEW"])
        self.assertEqual(
            result["summary"]["counts"],
            {"PASS": 1, "FAIL": 1, "FLAG_FOR_REVIEW": 1},
        )
        self.assertEqual(result["summary"]["total_scenarios"], 3)
        self.assertIn("simulation", result["mode"])
        for item in result["scenarios"]:
            self.assertTrue(item["human_review_required"])
            self.assertIn("human review", item["rubric_scope"])

    def test_intermediate_states_recorded_for_every_step(self) -> None:
        result = example.evaluate_scenarios()
        for scenario in result["scenarios"]:
            steps = [state["step"] for state in scenario["intermediate_states"]]
            self.assertEqual(tuple(steps), example.STEP_NAMES)
            example.verify_state_invariants(scenario)
        example.verify_suite_invariants(result)

    def test_invariant_catches_tampered_intermediate_state_or_status(self) -> None:
        result = example.evaluate_scenarios()
        missing_asset_eval = copy.deepcopy(result["scenarios"][1])
        self.assertEqual(missing_asset_eval["status"], "FAIL")

        # Deliberate wrong output contradicting recorded step2 missing_fields=['asset']
        missing_asset_eval["status"] = "PASS"
        with self.assertRaises(AssertionError):
            example.verify_state_invariants(missing_asset_eval)

        # Deliberate mismatch inside step4 verdict
        tampered_step4 = copy.deepcopy(result["scenarios"][0])
        tampered_step4["intermediate_states"][3]["status"] = "FAIL"
        with self.assertRaises(AssertionError):
            example.verify_state_invariants(tampered_step4)

        # Deliberate wrong suite summary tally
        tampered_suite = copy.deepcopy(result)
        tampered_suite["summary"]["counts"]["PASS"] = 3
        with self.assertRaises(AssertionError):
            example.verify_suite_invariants(tampered_suite)

    def test_boundary_whitespace_and_omitted_fields_fail(self) -> None:
        whitespace_asset = {
            "scenario_id": "ws-asset",
            "lesson_section": "3.1 Model deployment",
            "asset": "   ",
            "threat": "Unauthenticated endpoint exposure",
            "control": "Enable authentication on ACI endpoint",
            "residual_risk": "Low",
        }
        res_ws = example.evaluate_scenario(whitespace_asset)
        self.assertEqual(res_ws["status"], "FAIL")
        self.assertEqual(res_ws["intermediate_states"][1]["missing_fields"], ["asset"])

        omitted_asset = dict(whitespace_asset)
        del omitted_asset["asset"]
        res_omitted = example.evaluate_scenario(omitted_asset)
        self.assertEqual(res_omitted["status"], "FAIL")
        self.assertEqual(res_omitted["intermediate_states"][1]["missing_fields"], ["asset"])

    def test_boundary_unknown_threat_topic_flagged_for_review(self) -> None:
        unknown_topic = {
            "scenario_id": "unknown-topic",
            "lesson_section": "2.1 Create an Azure ML workspace",
            "asset": "Notebook workspace snapshot",
            "threat": "Sudden solar flare outage",
            "control": "Keep offline backups",
            "residual_risk": "Moderate",
        }
        res = example.evaluate_scenario(unknown_topic)
        self.assertEqual(res["status"], "FLAG_FOR_REVIEW")
        self.assertEqual(res["intermediate_states"][2]["matched_threat_topics"], [])

    def test_boundary_case_insensitive_consistency_passes(self) -> None:
        upper_case = {
            "scenario_id": "case-insensitive",
            "lesson_section": "3.2 Endpoint consumption",
            "asset": "ACI scoring URL",
            "threat": "UNAUTHENTICATED ENDPOINT ACCESS",
            "control": "Require AUTHENTICATION and HTTPS with rotated API KEY",
            "residual_risk": "Low",
        }
        res = example.evaluate_scenario(upper_case)
        self.assertEqual(res["status"], "PASS")

    def test_failure_invalid_inputs_raise_errors(self) -> None:
        with self.assertRaises(ValueError):
            example.evaluate_scenarios([])
        with self.assertRaises(TypeError):
            example.evaluate_scenarios("not-a-list")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            example.evaluate_scenario("not-a-dict")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            example.evaluate_scenario(
                {
                    "lesson_section": "3.2 Endpoint consumption",
                    "asset": 123,  # type: ignore[dict-item]
                    "threat": "x",
                    "control": "y",
                    "residual_risk": "z",
                }
            )

    def test_deliberate_wrong_result_assertion_fails(self) -> None:
        result = example.evaluate_scenarios()
        with self.assertRaises(AssertionError):
            self.assertEqual(result["summary"]["statuses"], ["PASS", "PASS", "PASS"])

    def test_fresh_process_cli_normal_and_failure_exits(self) -> None:
        script = str(LAB_DIR / "example.py")

        ok_proc = subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok_proc.returncode, 0, msg=ok_proc.stderr)
        payload = json.loads(ok_proc.stdout)
        self.assertEqual(payload["summary"]["statuses"], ["PASS", "FAIL", "FLAG_FOR_REVIEW"])

        wrong_proc = subprocess.run(
            [sys.executable, script, "--expected-statuses", "PASS,PASS,PASS"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(wrong_proc.returncode, 0)

        missing_file_proc = subprocess.run(
            [sys.executable, script, "--scenarios-file", str(LAB_DIR / "does_not_exist.json")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(missing_file_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
