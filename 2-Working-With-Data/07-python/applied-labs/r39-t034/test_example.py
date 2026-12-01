"""Unit tests for R39-T034 fit/transform separation, state trace, and invariants."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from example import (
    DEFAULT_TRAIN,
    DEFAULT_VALIDATION,
    LeakageSafeMeanImputer,
    verify_fit_transform_invariant,
)


class TestLeakageSafeMeanImputer(unittest.TestCase):
    def test_normal_train_mean_three_applied_to_validation_without_refitting(self) -> None:
        imputer = LeakageSafeMeanImputer().fit(DEFAULT_TRAIN)
        self.assertEqual(imputer.train_mean, 3.0)

        out = imputer.transform(DEFAULT_VALIDATION)
        self.assertEqual(out, [100, 3])
        self.assertNotEqual(out, [100, 100])
        verify_fit_transform_invariant(imputer, DEFAULT_VALIDATION, out)

    def test_intermediate_trace_records_init_fit_and_transform_states(self) -> None:
        imputer = LeakageSafeMeanImputer()
        self.assertEqual([s.step for s in imputer.trace], ["init"])
        self.assertFalse(imputer.trace[0].fitted)

        imputer.fit(DEFAULT_TRAIN)
        self.assertEqual([s.step for s in imputer.trace], ["init", "fit"])
        self.assertEqual(imputer.trace[1].train_mean, 3.0)
        self.assertEqual(imputer.trace[1].train_non_missing_count, 2)
        self.assertEqual(imputer.trace[1].train_missing_count, 1)

        out = imputer.transform(DEFAULT_VALIDATION)
        self.assertEqual([s.step for s in imputer.trace], ["init", "fit", "transform_validation"])
        self.assertEqual(imputer.trace[2].train_mean, 3.0)
        self.assertEqual(imputer.trace[2].imputed_positions, (1,))
        self.assertEqual(imputer.trace[2].output, (100, 3))
        verify_fit_transform_invariant(imputer, DEFAULT_VALIDATION, out)

    def test_all_missing_and_empty_training_rejected(self) -> None:
        with self.assertRaises(ValueError):
            LeakageSafeMeanImputer().fit([None, None])
        with self.assertRaises(ValueError):
            LeakageSafeMeanImputer().fit([float("nan")])
        with self.assertRaises(ValueError):
            LeakageSafeMeanImputer().fit([])

    def test_transform_before_fit_and_invalid_type_rejected(self) -> None:
        with self.assertRaises(RuntimeError):
            LeakageSafeMeanImputer().transform([100, None])
        with self.assertRaises(TypeError):
            LeakageSafeMeanImputer().fit([2, "bad"])  # type: ignore[list-item]

    def test_boundary_no_missing_validation_and_single_train_value(self) -> None:
        imputer = LeakageSafeMeanImputer().fit([5])
        out = imputer.transform([10, 20])
        self.assertEqual(out, [10, 20])
        self.assertEqual(imputer.trace[-1].imputed_positions, ())
        verify_fit_transform_invariant(imputer, [10, 20], out)

    def test_invariant_fails_on_refit_leakage_output(self) -> None:
        imputer = LeakageSafeMeanImputer().fit(DEFAULT_TRAIN)
        imputer.transform(DEFAULT_VALIDATION)
        with self.assertRaises(AssertionError):
            verify_fit_transform_invariant(imputer, DEFAULT_VALIDATION, [100, 100])

    def test_cli_fresh_process_normal_and_all_missing_failure(self) -> None:
        ok_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(ok_proc.stdout)
        self.assertEqual(payload["train_mean"], 3)
        self.assertEqual(payload["validation_output"], [100, 3])
        self.assertEqual([s["step"] for s in payload["trace"]], ["init", "fit", "transform_validation"])

        fail_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py"), "--train", "None,None"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(fail_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
