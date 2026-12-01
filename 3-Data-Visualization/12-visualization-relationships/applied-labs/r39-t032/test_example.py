"""Unit tests for R39-T032 category summary and boundary/alignment checks."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from example import (
    DEFAULT_ROWS,
    summarize_categories,
    verify_summary_alignment,
)


class TestCategorySummaryBoundary(unittest.TestCase):
    def test_normal_default_rows_aligned_summary(self) -> None:
        summary = summarize_categories(DEFAULT_ROWS)
        self.assertEqual(summary.labels, ("A", "B", "C"))
        self.assertEqual(summary.counts, (2, 1, 3))
        self.assertEqual(summary.total, 6)
        self.assertEqual(summary.format_line(), "A=2,B=1,C=3,total=6")

    def test_filtered_ab_gives_total_three(self) -> None:
        summary = summarize_categories(DEFAULT_ROWS, allowed_categories=("A", "B"))
        self.assertEqual(summary.labels, ("A", "B"))
        self.assertEqual(summary.counts, (2, 1))
        self.assertEqual(summary.total, 3)
        self.assertEqual(summary.format_line(), "A=2,B=1,total=3")

    def test_smallest_valid_single_row(self) -> None:
        summary = summarize_categories(["A"])
        self.assertEqual(summary.labels, ("A",))
        self.assertEqual(summary.counts, (1,))
        self.assertEqual(summary.total, 1)
        self.assertEqual(summary.format_line(), "A=1,total=1")

    def test_boundary_empty_rows_and_disjoint_filter(self) -> None:
        empty_summary = summarize_categories([])
        self.assertEqual(empty_summary.labels, ())
        self.assertEqual(empty_summary.counts, ())
        self.assertEqual(empty_summary.total, 0)
        self.assertEqual(empty_summary.format_line(), "total=0")

        disjoint = summarize_categories(DEFAULT_ROWS, allowed_categories=("Z",))
        self.assertEqual(disjoint.total, 0)
        self.assertEqual(disjoint.format_line(), "total=0")

    def test_boundary_duplicate_filter_does_not_double_count(self) -> None:
        summary = summarize_categories(DEFAULT_ROWS, allowed_categories=("A", "A"))
        self.assertEqual(summary.labels, ("A",))
        self.assertEqual(summary.counts, (2,))
        self.assertEqual(summary.total, 2)

    def test_invalid_blank_or_non_string_rows_fail(self) -> None:
        with self.assertRaises(ValueError):
            summarize_categories(["A", ""])
        with self.assertRaises(ValueError):
            summarize_categories(["A", "   "])
        with self.assertRaises(TypeError):
            summarize_categories(["A", None])  # type: ignore[list-item]

    def test_alignment_mismatch_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            verify_summary_alignment(("A", "B"), (2, 1), total=6)
        with self.assertRaises(ValueError):
            verify_summary_alignment(("A", "B"), (2,), total=2)

    def test_cli_fresh_process_normal_and_filtered(self) -> None:
        full_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(full_proc.stdout.strip(), "A=2,B=1,C=3,total=6")

        filtered_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py"), "--filter", "A,B"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(filtered_proc.stdout.strip(), "A=2,B=1,total=3")


if __name__ == "__main__":
    unittest.main()
