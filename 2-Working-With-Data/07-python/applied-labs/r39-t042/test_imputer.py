"""Unit tests for 2-Working-With-Data/07-python/applied-labs/r39-t042/example.py."""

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


class TestTrainMeanImputer(unittest.TestCase):
    """Normal, smallest-valid, boundary, invalid, and CLI tests."""

    def test_canonical_fit_on_train_only_no_validation_leakage(self) -> None:
        imputer = example.TrainMeanImputer()
        imputer.fit([2, None, 4])
        self.assertEqual(imputer.mean_, 3.0)
        self.assertEqual(imputer.observed_count_, 2)
        self.assertEqual(imputer.missing_count_, 1)

        transformed = imputer.transform([100, None])
        self.assertEqual(transformed, [100.0, 3.0])
        self.assertNotEqual(transformed, [100.0, 100.0])
        # Stored mean and fit call count must remain unchanged after transform
        self.assertEqual(imputer.mean_, 3.0)
        self.assertEqual(imputer.fit_calls_, 1)

    def test_smallest_valid_training_inputs(self) -> None:
        imp_single = example.TrainMeanImputer().fit([5])
        self.assertEqual(imp_single.observed_count_, 1)
        self.assertEqual(imp_single.mean_, 5.0)
        self.assertEqual(imp_single.transform([None]), [5.0])

        imp_one_valid_with_none = example.TrainMeanImputer().fit([None, 5])
        self.assertEqual(imp_one_valid_with_none.observed_count_, 1)
        self.assertEqual(imp_one_valid_with_none.mean_, 5.0)

    def test_boundary_validation_all_missing_and_empty_and_fit_transform(self) -> None:
        imputer = example.TrainMeanImputer().fit([2, None, 4])
        self.assertEqual(imputer.transform([None, None]), [3.0, 3.0])
        self.assertEqual(imputer.transform([]), [])
        self.assertEqual(imputer.transform([10, 20]), [10.0, 20.0])

        ft_result = example.TrainMeanImputer().fit_transform([2, None, 4])
        self.assertEqual(ft_result, [2.0, 3.0, 4.0])

    def test_invalid_all_missing_and_empty_training_rejected(self) -> None:
        for bad_train in ([], [None], [None, None]):
            with self.subTest(bad_train=bad_train):
                with self.assertRaises(ValueError):
                    example.TrainMeanImputer().fit(bad_train)

    def test_invalid_transform_before_fit_and_bad_types(self) -> None:
        with self.assertRaises(example.NotFittedError):
            example.TrainMeanImputer().transform([1, None])

        for bad_val in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad_val=bad_val):
                with self.assertRaises(ValueError):
                    example.TrainMeanImputer().fit([1, bad_val])

        with self.assertRaises(TypeError):
            example.TrainMeanImputer().fit([True, 2])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            example.TrainMeanImputer().fit("2,4")  # type: ignore[arg-type]

    def test_deliberate_wrong_leaky_result_fails(self) -> None:
        imputer = example.TrainMeanImputer().fit([2, None, 4])
        actual = imputer.transform([100, None])
        with self.assertRaises(AssertionError):
            self.assertEqual(actual, [100.0, 100.0])

    def test_fixture_suite_and_fresh_process_cli(self) -> None:
        script = str(LAB_DIR / "example.py")

        ok_proc = subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok_proc.returncode, 0, msg=ok_proc.stderr)
        payload = json.loads(ok_proc.stdout)
        self.assertEqual(payload["cases"]["canonical_no_leakage"]["transformed_validation"], [100.0, 3.0])

        all_missing_proc = subprocess.run(
            [sys.executable, script, "--train", "None,None", "--validation", "100,None"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(all_missing_proc.returncode, 0)

        leaky_assert_proc = subprocess.run(
            [
                sys.executable,
                script,
                "--train",
                "2,None,4",
                "--validation",
                "100,None",
                "--expected-validation",
                "100,100",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(leaky_assert_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
