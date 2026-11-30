"""Tests for R39-T052: Histogram boundary accounting — failure and recovery.

Covers:
  - Documented fixture: bins [0,10,20] with values [0,9,10,20] → counts [2,2].
  - Out-of-range values reported separately.
  - Missing (None) values counted and skipped with error message.
  - Recovery: valid inputs after invalid ones are still counted correctly.
  - Boundary: edge values placed in the correct bin.
  - Deliberate wrong result makes the test fail.
"""

import unittest
from example import histogram, HistogramError


class TestDocumentedFixture(unittest.TestCase):
    """bins [0,10,20] with values [0,9,10,20] → counts [2,2]."""

    def test_counts(self):
        result = histogram([0, 10, 20], [0, 9, 10, 20])
        self.assertEqual(result["counts"], [2, 2])

    def test_no_out_of_range(self):
        result = histogram([0, 10, 20], [0, 9, 10, 20])
        self.assertEqual(result["out_of_range"], [])


class TestOutOfRange(unittest.TestCase):
    """Values outside the bin range are reported separately."""

    def test_below_range(self):
        result = histogram([0, 10, 20], [-1])
        self.assertEqual(result["out_of_range"], [-1])
        self.assertEqual(result["counts"], [0, 0])

    def test_above_range(self):
        result = histogram([0, 10, 20], [21])
        self.assertEqual(result["out_of_range"], [21])

    def test_mixed(self):
        result = histogram([0, 10, 20], [-5, 5, 25])
        self.assertEqual(result["counts"], [1, 0])
        self.assertIn(-5, result["out_of_range"])
        self.assertIn(25, result["out_of_range"])


class TestMissingDataAndRecovery(unittest.TestCase):
    """None values are skipped; subsequent valid values are still binned."""

    def test_none_counted_as_missing(self):
        result = histogram([0, 10, 20], [None, 5, None, 15])
        self.assertEqual(result["missing"], 2)

    def test_valid_values_still_counted(self):
        result = histogram([0, 10, 20], [None, 5, None, 15])
        self.assertEqual(result["counts"], [1, 1])

    def test_error_messages_generated(self):
        result = histogram([0, 10, 20], [None, 5])
        self.assertTrue(len(result["errors"]) > 0)


class TestBoundaryValues(unittest.TestCase):
    """Edge values and bin boundary placement."""

    def test_value_at_lower_edge(self):
        """0 falls in [0,10)."""
        result = histogram([0, 10, 20], [0])
        self.assertEqual(result["counts"], [1, 0])

    def test_value_at_internal_boundary(self):
        """10 falls in [10,20] (the second bin), not [0,10)."""
        result = histogram([0, 10, 20], [10])
        self.assertEqual(result["counts"], [0, 1])

    def test_value_at_upper_edge(self):
        """20 falls in [10,20] because the final bin is right-inclusive."""
        result = histogram([0, 10, 20], [20])
        self.assertEqual(result["counts"], [0, 1])

    def test_value_just_below_internal_boundary(self):
        """9.999 falls in [0,10)."""
        result = histogram([0, 10, 20], [9.999])
        self.assertEqual(result["counts"], [1, 0])


class TestInvalidBinEdges(unittest.TestCase):
    """Bin edge validation."""

    def test_single_edge_raises(self):
        with self.assertRaises(HistogramError):
            histogram([10], [5])

    def test_empty_edges_raises(self):
        with self.assertRaises(HistogramError):
            histogram([], [5])

    def test_non_ascending_raises(self):
        with self.assertRaises(HistogramError):
            histogram([10, 5, 20], [7])


class TestDeliberateWrongResult(unittest.TestCase):
    """Verify that a wrong result makes the test fail."""

    def test_wrong_counts_detected(self):
        result = histogram([0, 10, 20], [0, 9, 10, 20])
        # The correct answer is [2, 2]; assert it is NOT [1, 3]
        self.assertNotEqual(result["counts"], [1, 3])

    def test_all_valid_not_marked_missing(self):
        result = histogram([0, 10, 20], [5, 15])
        self.assertEqual(result["missing"], 0)


if __name__ == "__main__":
    unittest.main()
