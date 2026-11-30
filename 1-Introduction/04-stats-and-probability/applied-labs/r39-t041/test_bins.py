"""Unit tests for 1-Introduction/04-stats-and-probability/applied-labs/r39-t041/example.py."""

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


class TestStatsProbabilityBins(unittest.TestCase):
    """Normal, boundary, failure, concept-mapping, and fresh-process CLI tests."""

    def test_canonical_half_open_and_final_right_inclusive(self) -> None:
        result = example.count_in_bins([0, 9, 10, 20], [0, 10, 20])
        self.assertEqual(result["counts"], [2, 2])
        self.assertEqual(result["intervals"], ["[0, 10)", "[10, 20]"])
        self.assertEqual(result["outside_range"], [])
        self.assertEqual(result["outside_count"], 0)
        self.assertEqual(result["in_range_count"], 4)
        self.assertEqual(result["total_count"], 4)

    def test_outside_range_reported_separately_preserving_total(self) -> None:
        result = example.count_in_bins([-2, 0, 9, 10, 20, 25], [0, 10, 20])
        self.assertEqual(result["counts"], [2, 2])
        self.assertEqual(result["below_range"], [-2.0])
        self.assertEqual(result["above_range"], [25.0])
        self.assertEqual(result["outside_range"], [-2.0, 25.0])
        self.assertEqual(result["in_range_count"] + result["outside_count"], result["total_count"])

    def test_concept_mapping_connects_public_inputs_and_outputs(self) -> None:
        result = example.count_in_bins()
        mapping = result["concept_mapping"]
        for key in (
            "input.values",
            "input.bins",
            "output.intervals",
            "output.counts",
            "output.in_range_count",
            "output.outside_range",
            "output.total_count",
        ):
            self.assertIn(key, mapping)
            self.assertTrue(mapping[key])

    def test_boundary_single_bin_and_empty_values_and_floats(self) -> None:
        single = example.count_in_bins([-1, 0, 5, 10, 11], [0, 10])
        self.assertEqual(single["counts"], [3])
        self.assertEqual(single["intervals"], ["[0, 10]"])
        self.assertEqual(single["outside_range"], [-1.0, 11.0])

        empty = example.count_in_bins([], [0, 10, 20])
        self.assertEqual(empty["counts"], [0, 0])
        self.assertEqual(empty["total_count"], 0)

        floats = example.count_in_bins([-0.1, 0.0, 9.99, 10.0, 20.0, 20.1], [0.0, 10.0, 20.0])
        self.assertEqual(floats["counts"], [2, 2])
        self.assertEqual(floats["outside_range"], [-0.1, 20.1])

    def test_failure_invalid_bins_and_values_rejected(self) -> None:
        for bad_bins in ([], [10], [0, 10, 10], [20, 10, 0]):
            with self.subTest(bad_bins=bad_bins):
                with self.assertRaises(ValueError):
                    example.count_in_bins([0, 5], bad_bins)

        for bad_val in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad_val=bad_val):
                with self.assertRaises(ValueError):
                    example.count_in_bins([0, bad_val], [0, 10, 20])

        with self.assertRaises(TypeError):
            example.count_in_bins([True, 5], [0, 10, 20])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            example.count_in_bins("012", [0, 10, 20])  # type: ignore[arg-type]

    def test_deliberate_wrong_result_fails(self) -> None:
        result = example.count_in_bins([0, 9, 10, 20], [0, 10, 20])
        with self.assertRaises(AssertionError):
            self.assertEqual(result["counts"], [3, 1])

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
        self.assertEqual(payload["counts"], [2, 2])
        self.assertEqual(payload["outside_range"], [])

        wrong_proc = subprocess.run(
            [sys.executable, script, "--expected-counts", "3,1"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(wrong_proc.returncode, 0)

        bad_bins_proc = subprocess.run(
            [sys.executable, script, "--bins", "10,10,20"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(bad_bins_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
