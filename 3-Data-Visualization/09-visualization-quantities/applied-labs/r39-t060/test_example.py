"""Unit tests for the minimal chart-data consistency example (R39-T060)."""

import unittest

from example import summarize_categories, verify_chart_consistency


class TestMinimalQuantitiesSummary(unittest.TestCase):
    """Covers worked fixtures, boundary/failure cases, and deliberate failure test."""

    def test_exact_worked_fixture_regression(self):
        # Exact task contract: A,A,B,C,C,C -> A=2, B=1, C=3, total=6.
        result = summarize_categories(["A", "A", "B", "C", "C", "C"])
        self.assertEqual(result["labels"], ["A", "B", "C"])
        self.assertEqual(result["counts"], [2, 1, 3])
        self.assertEqual(result["total"], 6)
        self.assertTrue(result["consistent"])

    def test_exact_filtered_fixture_regression(self):
        # Exact task contract: filtering A,A,B,C,C,C to A/B -> total=3.
        result = summarize_categories(
            ["A", "A", "B", "C", "C", "C"], selected_categories=["A", "B"]
        )
        self.assertEqual(result["labels"], ["A", "B"])
        self.assertEqual(result["counts"], [2, 1])
        self.assertEqual(result["total"], 3)
        self.assertTrue(result["consistent"])

    def test_empty_rows_boundary(self):
        result = summarize_categories([])
        self.assertEqual(result["labels"], [])
        self.assertEqual(result["counts"], [])
        self.assertEqual(result["total"], 0)
        self.assertTrue(result["consistent"])

    def test_one_category_only_boundary(self):
        result = summarize_categories(["A", "A", "A"])
        self.assertEqual(result["labels"], ["A"])
        self.assertEqual(result["counts"], [3])
        self.assertEqual(result["total"], 3)
        self.assertTrue(result["consistent"])

    def test_unknown_category_in_filter_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_categories(["A", "B"], selected_categories=["Z"])

    def test_empty_filter_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_categories(["A", "B"], selected_categories=[])

    def test_blank_or_missing_row_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_categories(["A", ""])
        with self.assertRaises(ValueError):
            summarize_categories(["A", None])

    def test_mismatched_labels_and_counts_detected(self):
        # Swapped counts or mismatched list lengths fail consistency check.
        self.assertFalse(
            verify_chart_consistency(["A", "A", "B"], ["A", "B"], [1, 2], 3)
        )
        self.assertFalse(
            verify_chart_consistency(["A", "A", "B"], ["A"], [2, 1], 3)
        )

    def test_stale_total_detected(self):
        # Filtered slice has 3 rows, so a stale total of 6 must fail consistency check.
        self.assertFalse(
            verify_chart_consistency(["A", "A", "B"], ["A", "B"], [2, 1], 6)
        )

    def test_deliberate_wrong_result_fails_assertion(self):
        # Proves that checking against a wrong expected total raises AssertionError.
        result = summarize_categories(["A", "A", "B", "C", "C", "C"])
        wrong_total = 99
        with self.assertRaises(AssertionError):
            self.assertEqual(result["total"], wrong_total)


if __name__ == "__main__":
    unittest.main()
