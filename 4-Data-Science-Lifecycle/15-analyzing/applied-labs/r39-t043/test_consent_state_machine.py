"""Unit tests for 4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043/example.py."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class TestConsentStateMachine(unittest.TestCase):
    """Normal, boundary, failure, and reference-comparison tests."""

    def test_denied_consent_never_calls_model_stub(self) -> None:
        calls = []

        def spy_stub(request_id: str, sample_size: int):
            calls.append((request_id, sample_size))
            return example.local_model_stub(request_id, sample_size)

        req = example.ClientSamplingRequest("req-deny", sample_size=3, model_stub=spy_stub)
        self.assertEqual(req.state, "pending")
        snap = req.decide("deny")
        self.assertEqual(snap["state"], "denied")
        self.assertEqual(snap["model_calls"], 0)
        self.assertIsNone(snap["sample_result"])
        self.assertEqual(calls, [])

    def test_approved_consent_calls_model_stub_once(self) -> None:
        calls = []

        def spy_stub(request_id: str, sample_size: int):
            calls.append((request_id, sample_size))
            return example.local_model_stub(request_id, sample_size)

        req = example.ClientSamplingRequest("req-approve", sample_size=3, model_stub=spy_stub)
        snap = req.decide("approve")
        self.assertEqual(snap["state"], "approved")
        self.assertEqual(snap["model_calls"], 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(snap["sample_result"]), 3)

    def test_completed_request_cannot_be_approved_again(self) -> None:
        approved_req = example.ClientSamplingRequest("req-1", sample_size=2)
        approved_req.decide("approve")
        with self.assertRaises(example.DuplicateDecisionError):
            approved_req.decide("approve")
        self.assertEqual(approved_req.state, "approved")
        self.assertEqual(approved_req.model_calls, 1)

        denied_req = example.ClientSamplingRequest("req-2", sample_size=2)
        denied_req.decide("deny")
        with self.assertRaises(example.DuplicateDecisionError):
            denied_req.decide("approve")
        self.assertEqual(denied_req.state, "denied")
        self.assertEqual(denied_req.model_calls, 0)

    def test_boundary_pending_and_deny_after_approve_and_min_sample_size(self) -> None:
        pending = example.run_direct_sequence([], request_id="req-pending", sample_size=1)
        self.assertEqual(pending["final_state"], "pending")
        self.assertEqual(pending["model_calls"], 0)
        self.assertFalse(pending["duplicate_rejected"])

        deny_after_approve = example.run_direct_sequence(
            [" APPROVE ", " Deny "],
            request_id="req-mixed",
            sample_size=1,
        )
        self.assertEqual(deny_after_approve["final_state"], "approved")
        self.assertEqual(deny_after_approve["model_calls"], 1)
        self.assertTrue(deny_after_approve["duplicate_rejected"])
        self.assertEqual(len(deny_after_approve["sample_result"]), 1)

    def test_direct_matches_independent_expected_table_across_all_scenarios(self) -> None:
        comparison = example.compare_direct_vs_reference()
        self.assertTrue(comparison["all_match"])
        self.assertEqual(comparison["mismatches"], [])
        self.assertEqual(comparison["total_scenarios"], 5)
        self.assertIn("mock", comparison["mode"])

        by_id = {entry["scenario_id"]: entry for entry in comparison["comparisons"]}
        self.assertEqual(by_id["approved-once"]["direct"]["final_state"], "approved")
        self.assertEqual(by_id["approved-once"]["direct"]["model_calls"], 1)
        self.assertEqual(by_id["denied-once"]["direct"]["final_state"], "denied")
        self.assertEqual(by_id["denied-once"]["direct"]["model_calls"], 0)
        self.assertEqual(by_id["duplicate-approve-rejected"]["direct"]["model_calls"], 1)
        self.assertTrue(by_id["duplicate-approve-rejected"]["direct"]["duplicate_rejected"])

    def test_deliberate_wrong_reference_result_causes_mismatch_failure(self) -> None:
        def wrong_reference(decisions):
            ref = example.independent_reference_eval(decisions)
            if list(decisions) == ["approve", "approve"]:
                # Deliberate wrong expectation: claims duplicate approve called model twice
                ref["model_calls"] = 2
            return ref

        comparison = example.compare_direct_vs_reference(reference_fn=wrong_reference)
        self.assertFalse(comparison["all_match"])
        self.assertEqual(comparison["mismatches"], ["duplicate-approve-rejected"])
        with self.assertRaises(AssertionError):
            self.assertTrue(comparison["all_match"])

    def test_failure_invalid_inputs_raise_errors(self) -> None:
        req = example.ClientSamplingRequest("req-invalid", sample_size=2)
        with self.assertRaises(ValueError):
            req.decide("maybe")
        with self.assertRaises(TypeError):
            req.decide(123)  # type: ignore[arg-type]

        with self.assertRaises(ValueError):
            example.ClientSamplingRequest("", sample_size=2)
        with self.assertRaises(ValueError):
            example.ClientSamplingRequest("req-bad-size", sample_size=0)
        with self.assertRaises(ValueError):
            example.ClientSamplingRequest("req-bool-size", sample_size=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            example.ClientSamplingRequest("req-bad-stub", model_stub="not-callable")  # type: ignore[arg-type]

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
        self.assertTrue(payload["all_match"])

        wrong_calls_proc = subprocess.run(
            [
                sys.executable,
                script,
                "--decisions",
                "approve,approve",
                "--expected-calls",
                "2",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(wrong_calls_proc.returncode, 0)

        bad_decision_proc = subprocess.run(
            [sys.executable, script, "--decisions", "invalid_action"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(bad_decision_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
