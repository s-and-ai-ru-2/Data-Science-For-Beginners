"""Unit tests for the histogram boundary accounting experiment (R39-T058)."""

import math
import unittest

from example import count_histogram_bins, run_three_config_comparison


class TestHistogramBoundaryAccounting(unittest.TestCase):
    """Covers normal, boundary, outside-range, validation, and comparison cases."""

    def test_exact_worked_fixture_regression(self):
        # Exact task contract: edges [0, 10, 20] with values [0, 9, 10, 20] -> [2, 2].
        result = count_histogram_bins([0, 9, 10, 20], [0, 10, 20])
        self.assertEqual(result["counts"], [2, 2])
        self.assertEqual(result["below"], [])
        self.assertEqual(result["above"], [])
        self.assertEqual(result["outside_count"], 0)
        self.assertEqual(result["total_values"], 4)
        self.assertTrue(result["accounting_ok"])

    def test_boundary_edges_half_open_and_final_right_inclusive(self):
        # 0 goes in [0, 10), 10 goes in [10, 20], and 20 is included in the final bin.
        result = count_histogram_bins([0, 10, 20], [0, 10, 20])
        self.assertEqual(result["counts"], [1, 2])
        self.assertEqual(result["outside_count"], 0)
        self.assertTrue(result["accounting_ok"])

    def test_outside_values_reported_separately(self):
        # -1 is below 0 and 21 is above 20; neither is added to any bin count.
        result = count_histogram_bins([-1, 0, 9, 10, 20, 21], [0, 10, 20])
        self.assertEqual(result["counts"], [2, 2])
        self.assertEqual(result["below"], [-1])
        self.assertEqual(result["above"], [21])
        self.assertEqual(result["outside_count"], 2)
        self.assertEqual(result["total_values"], 6)
        self.assertTrue(result["accounting_ok"])

    def test_empty_values_returns_zero_counts(self):
        result = count_histogram_bins([], [0, 10, 20])
        self.assertEqual(result["counts"], [0, 0])
        self.assertEqual(result["below"], [])
        self.assertEqual(result["above"], [])
        self.assertEqual(result["outside_count"], 0)
        self.assertEqual(result["total_values"], 0)
        self.assertTrue(result["accounting_ok"])

    def test_single_bin_is_fully_inclusive(self):
        # With 2 edges, there is only 1 bin, which is the final bin [0, 10].
        result = count_histogram_bins([-1, 0, 5, 10, 11], [0, 10])
        self.assertEqual(result["counts"], [3])
        self.assertEqual(result["below"], [-1])
        self.assertEqual(result["above"], [11])
        self.assertTrue(result["accounting_ok"])

    def test_unsorted_edges_raise_value_error(self):
        with self.assertRaises(ValueError):
            count_histogram_bins([1, 2], [0, 20, 10])

    def test_duplicate_edges_raise_value_error(self):
        with self.assertRaises(ValueError):
            count_histogram_bins([1, 2], [0, 10, 10, 20])

    def test_fewer_than_two_edges_raise_value_error(self):
        with self.assertRaises(ValueError):
            count_histogram_bins([1, 2], [10])
        with self.assertRaises(ValueError):
            count_histogram_bins([1, 2], [])

    def test_nan_value_or_edge_raises_value_error(self):
        with self.assertRaises(ValueError):
            count_histogram_bins([math.nan], [0, 10, 20])
        with self.assertRaises(ValueError):
            count_histogram_bins([5], [0, math.nan, 20])

    def test_three_config_comparison_correctness_and_tradeoff(self):
        comparison = run_three_config_comparison()
        rows = comparison["results"]
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(row["correct"] for row in rows))
        # Deterministic comparison count increases as bin count grows from 2 -> 4 -> 10.
        self.assertLess(rows[0]["comparisons"], rows[1]["comparisons"])
        self.assertLess(rows[1]["comparisons"], rows[2]["comparisons"])

    def test_deliberate_wrong_result_fails_assertion(self):
        # Proves that a wrong bin count fails an equality check with AssertionError.
        result = count_histogram_bins([0, 9, 10, 20], [0, 10, 20])
        wrong_counts = [3, 1]
        with self.assertRaises(AssertionError):
            self.assertEqual(result["counts"], wrong_counts)


if __name__ == "__main__":
    unittest.main()
