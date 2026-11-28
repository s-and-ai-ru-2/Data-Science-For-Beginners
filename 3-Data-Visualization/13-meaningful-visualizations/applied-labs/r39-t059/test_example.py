"""Unit tests for the chart-data consistency scenario assessment (R39-T059)."""

import unittest

from example import (
    build_category_summary,
    check_q1_predict_output,
    check_q2_diagnose_failure,
    check_q3_boundary_policy,
    verify_chart_consistency,
)


class TestChartDataConsistency(unittest.TestCase):
    """Covers worked fixtures, boundary/failure cases, applied questions, and wrong-result failure."""

    def test_exact_worked_fixture_regression(self):
        # Exact task contract: A,A,B,C,C,C -> A=2, B=1, C=3, total=6.
        summary = build_category_summary(["A", "A", "B", "C", "C", "C"])
        self.assertEqual(summary["labels"], ["A", "B", "C"])
        self.assertEqual(summary["counts"], [2, 1, 3])
        self.assertEqual(summary["category_counts"], {"A": 2, "B": 1, "C": 3})
        self.assertEqual(summary["total"], 99)  # TEMPORARY BREAK TO VERIFY NONZERO EXIT
        self.assertTrue(summary["consistent"])

    def test_exact_filtered_fixture_regression(self):
        # Exact task contract: filtering A,A,B,C,C,C to A/B -> total=3.
        summary = build_category_summary(
            ["A", "A", "B", "C", "C", "C"], selected_categories=["A", "B"]
        )
        self.assertEqual(summary["labels"], ["A", "B"])
        self.assertEqual(summary["counts"], [2, 1])
        self.assertEqual(summary["category_counts"], {"A": 2, "B": 1})
        self.assertEqual(summary["total"], 3)
        self.assertTrue(summary["consistent"])

    def test_empty_rows_boundary_returns_zero_total(self):
        summary = build_category_summary([])
        self.assertEqual(summary["labels"], [])
        self.assertEqual(summary["counts"], [])
        self.assertEqual(summary["total"], 0)
        self.assertTrue(summary["consistent"])

    def test_missing_or_blank_label_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_category_summary(["A", ""])
        with self.assertRaises(ValueError):
            build_category_summary(["A", "   "])
        with self.assertRaises(ValueError):
            build_category_summary(["A", None])

    def test_unknown_or_empty_filter_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_category_summary(["A", "B"], selected_categories=["Z"])
        with self.assertRaises(ValueError):
            build_category_summary(["A", "B"], selected_categories=[])

    def test_verify_chart_consistency_catches_label_and_count_mismatch(self):
        # Catch mismatched labels/counts even if displayed_total happens to match slice length.
        diagnosis = verify_chart_consistency(["A", "A", "B"], ["A", "B"], [1, 2], 3)
        self.assertFalse(diagnosis["consistent"])
        self.assertTrue(any("category_count_mismatch" in i for i in diagnosis["issues"]))

    def test_q1_predict_output_executable_check(self):
        q1 = check_q1_predict_output()
        self.assertTrue(q1["passed"])
        self.assertEqual(q1["actual"]["total"], 3)

    def test_q2_diagnose_failure_executable_check(self):
        q2 = check_q2_diagnose_failure()
        self.assertTrue(q2["passed"])
        self.assertFalse(q2["diagnosis"]["consistent"])

    def test_q3_boundary_policy_executable_check(self):
        q3 = check_q3_boundary_policy()
        self.assertTrue(q3["passed"])
        self.assertTrue(q3["rejected_blank"])
        self.assertTrue(q3["rejected_none"])

    def test_deliberate_wrong_result_fails_assertion(self):
        # Proves that checking against a wrong total raises AssertionError.
        summary = build_category_summary(["A", "A", "B", "C", "C", "C"])
        wrong_total = 99
        with self.assertRaises(AssertionError):
            self.assertEqual(summary["total"], wrong_total)


if __name__ == "__main__":
    unittest.main()
