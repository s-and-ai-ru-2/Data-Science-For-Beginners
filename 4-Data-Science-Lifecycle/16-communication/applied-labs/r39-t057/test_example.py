"""Unit tests for the R39-T057 chart-data consistency worked example."""

import os
import sys
import unittest

# Allow `python3 -m unittest discover ...` to import example.py cleanly.
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from example import (  # noqa: E402
    SAMPLE_FILTER,
    SAMPLE_ROWS,
    build_category_summary,
    find_consistency_errors,
    is_consistent,
)


class TestChartDataConsistency(unittest.TestCase):
    """Regression, boundary, and failure checks for category summaries."""

    def test_worked_example_regression(self):
        """Run the exact worked example as a regression test."""
        full_summary = build_category_summary(SAMPLE_ROWS)
        self.assertEqual(full_summary["labels"], ["A", "B", "C"])
        self.assertEqual(full_summary["counts"], [2, 1, 3])
        self.assertEqual(full_summary["by_category"], {"A": 2, "B": 1, "C": 3})
        self.assertEqual(full_summary["total"], 6)
        self.assertTrue(is_consistent(full_summary))

        filtered_summary = build_category_summary(
            SAMPLE_ROWS, selected_categories=SAMPLE_FILTER
        )
        self.assertEqual(filtered_summary["labels"], ["A", "B"])
        self.assertEqual(filtered_summary["counts"], [2, 1])
        self.assertEqual(filtered_summary["by_category"], {"A": 2, "B": 1})
        self.assertEqual(filtered_summary["total"], 3)
        self.assertTrue(is_consistent(filtered_summary))

    def test_boundary_cases(self):
        """Check empty rows, single-category rows, and unknown filter categories."""
        # Empty input list should produce empty labels/counts and total 0.
        empty_summary = build_category_summary([])
        self.assertEqual(empty_summary["labels"], [])
        self.assertEqual(empty_summary["counts"], [])
        self.assertEqual(empty_summary["total"], 0)
        self.assertTrue(is_consistent(empty_summary))

        # Single category only.
        single_summary = build_category_summary(["A", "A", "A"])
        self.assertEqual(single_summary["by_category"], {"A": 3})
        self.assertEqual(single_summary["total"], 3)
        self.assertTrue(is_consistent(single_summary))

        # Filter containing only an unknown category yields total 0.
        unknown_only = build_category_summary(SAMPLE_ROWS, selected_categories=["Z"])
        self.assertEqual(unknown_only["labels"], [])
        self.assertEqual(unknown_only["counts"], [])
        self.assertEqual(unknown_only["total"], 0)
        self.assertTrue(is_consistent(unknown_only))

        # Filter with one known and one unknown category ignores unknown safely.
        mixed_filter = build_category_summary(SAMPLE_ROWS, selected_categories=["B", "Z"])
        self.assertEqual(mixed_filter["by_category"], {"B": 1})
        self.assertEqual(mixed_filter["total"], 1)
        self.assertTrue(is_consistent(mixed_filter))

    def test_failure_cases_detect_inconsistent_summaries(self):
        """Ensure mismatched labels, stale totals, or bad counts are caught."""
        # Case 1: Labels reordered without reordering counts.
        mismatched_labels = build_category_summary(SAMPLE_ROWS)
        mismatched_labels["labels"] = ["B", "A", "C"]
        self.assertFalse(is_consistent(mismatched_labels))
        self.assertTrue(len(find_consistency_errors(mismatched_labels)) > 0)

        # Case 2: Filtered to A/B (count sum = 3) but displayed total left as 6.
        stale_total = build_category_summary(SAMPLE_ROWS, selected_categories=["A", "B"])
        stale_total["total"] = 6
        self.assertFalse(is_consistent(stale_total))

        # Case 3: Labels and counts length mismatch.
        extra_label = build_category_summary(SAMPLE_ROWS)
        extra_label["labels"].append("D")
        self.assertFalse(is_consistent(extra_label))

    def test_deliberate_wrong_result_fails(self):
        """Prove that asserting a wrong total causes a test assertion failure."""
        filtered_summary = build_category_summary(
            SAMPLE_ROWS, selected_categories=SAMPLE_FILTER
        )
        # Actual filtered total is 3, so expecting 6 must raise AssertionError.
        with self.assertRaises(AssertionError):
            self.assertEqual(filtered_summary["total"], 6)


if __name__ == "__main__":
    unittest.main()
