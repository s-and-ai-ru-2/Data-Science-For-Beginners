"""Unit tests for applied-labs/r39-t045/example.py."""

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


class TestDistributionBinning(unittest.TestCase):
    """Normal, boundary, failure, and adapter-contract tests."""

    def test_canonical_half_open_and_final_right_inclusive_bins(self) -> None:
        result = example.count_values_in_bins([0, 9, 10, 20], [0, 10, 20])
        self.assertEqual(result["counts"], [2, 2])
        self.assertEqual(result["intervals"], ["[0, 10)", "[10, 20]"])
        self.assertEqual(result["outside_range"], [])
        self.assertEqual(result["outside_count"], 0)
        self.assertEqual(result["in_range_count"], 4)
        self.assertEqual(result["total_count"], 4)

    def test_outside_range_values_reported_separately(self) -> None:
        result = example.count_values_in_bins([-5, 0, 9, 10, 20, 25], [0, 10, 20])
        self.assertEqual(result["counts"], [2, 2])
        self.assertEqual(result["below_range"], [-5.0])
        self.assertEqual(result["above_range"], [25.0])
        self.assertEqual(result["outside_range"], [-5.0, 25.0])
        self.assertEqual(result["outside_count"], 2)
        self.assertEqual(result["in_range_count"], 4)
        self.assertEqual(result["total_count"], 6)

    def test_multiple_bins_half_open_boundaries(self) -> None:
        result = example.count_values_in_bins([0, 10, 20, 30], [0, 10, 20, 30])
        self.assertEqual(result["counts"], [1, 1, 2])
        self.assertEqual(result["intervals"], ["[0, 10)", "[10, 20)", "[20, 30]"])

    def test_boundary_single_bin_is_inclusive_both_ends(self) -> None:
        result = example.count_values_in_bins([-1, 0, 5, 10, 11], [0, 10])
        self.assertEqual(result["counts"], [3])
        self.assertEqual(result["intervals"], ["[0, 10]"])
        self.assertEqual(result["below_range"], [-1.0])
        self.assertEqual(result["above_range"], [11.0])

    def test_boundary_empty_values(self) -> None:
        result = example.count_values_in_bins([], [0, 10, 20])
        self.assertEqual(result["counts"], [0, 0])
        self.assertEqual(result["outside_range"], [])
        self.assertEqual(result["outside_count"], 0)
        self.assertEqual(result["total_count"], 0)

    def test_boundary_negative_and_float_edges(self) -> None:
        result = example.count_values_in_bins(
            [-10.5001, -10.5, -0.0001, 0.0, 10.5, 10.5001],
            [-10.5, 0.0, 10.5],
        )
        self.assertEqual(result["counts"], [2, 2])
        self.assertEqual(result["below_range"], [-10.5001])
        self.assertEqual(result["above_range"], [10.5001])
        self.assertEqual(
            result["in_range_count"] + result["outside_count"],
            result["total_count"],
        )

    def test_failure_too_few_bin_edges(self) -> None:
        for bad_bins in ([], [10]):
            with self.subTest(bad_bins=bad_bins):
                with self.assertRaises(ValueError):
                    example.count_values_in_bins([0, 5], bad_bins)

    def test_failure_non_strictly_increasing_bins(self) -> None:
        for bad_bins in ([0, 10, 10], [20, 10, 0]):
            with self.subTest(bad_bins=bad_bins):
                with self.assertRaises(ValueError):
                    example.count_values_in_bins([0, 5], bad_bins)

    def test_failure_non_finite_numbers(self) -> None:
        for bad_val in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad_val=bad_val):
                with self.assertRaises(ValueError):
                    example.count_values_in_bins([0, bad_val], [0, 10, 20])
                with self.assertRaises(ValueError):
                    example.count_values_in_bins([0, 5], [0, bad_val, 20])

    def test_failure_invalid_types_rejected(self) -> None:
        with self.assertRaises(TypeError):
            example.count_values_in_bins([True, 5], [0, 10, 20])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            example.count_values_in_bins(["5"], [0, 10, 20])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            example.count_values_in_bins("012", [0, 10, 20])  # type: ignore[arg-type]

    def test_callable_interface_and_deterministic_local_adapter(self) -> None:
        first = example.run_distribution_check()
        second = example.run_distribution_check()
        self.assertEqual(first, second)
        self.assertEqual(first["counts"], [2, 2])
        self.assertEqual(first["outside_range"], [])
        self.assertIn("mock/simulation", first["mode"])
        self.assertGreaterEqual(len(first["unverified_real_service_behaviors"]), 3)

    def test_non_callable_dependency_rejected(self) -> None:
        with self.assertRaises(TypeError):
            example.run_distribution_check(data_feed="not-callable")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            example.run_distribution_check(backend="not-callable")  # type: ignore[arg-type]

    def test_deliberate_wrong_backend_result_is_caught(self) -> None:
        def faulty_backend(values, bins):
            # Deliberate bug: treats middle boundary 10 as belonging to the first bin -> [3, 1]
            return {
                "bins": list(bins),
                "intervals": ["[0, 10]", "(10, 20]"],
                "counts": [3, 1],
                "in_range_count": 4,
                "outside_range": [],
                "outside_count": 0,
                "below_range": [],
                "above_range": [],
                "total_count": len(values),
            }

        faulty_output = example.run_distribution_check(backend=faulty_backend)
        with self.assertRaises(AssertionError):
            self.assertEqual(faulty_output["counts"], [2, 2])

    def test_fresh_process_cli_normal_and_failure_exit_codes(self) -> None:
        script = str(LAB_DIR / "example.py")

        ok_proc = subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok_proc.returncode, 0, msg=ok_proc.stderr)
        payload = json.loads(ok_proc.stdout)
        self.assertEqual(payload["counts"], [2, 2])
        self.assertEqual(payload["outside_range"], [])

        bad_assert_proc = subprocess.run(
            [sys.executable, script, "--expected-counts", "3,1"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(bad_assert_proc.returncode, 0)

        bad_bins_proc = subprocess.run(
            [sys.executable, script, "--bins", "10,10,20"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(bad_bins_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
