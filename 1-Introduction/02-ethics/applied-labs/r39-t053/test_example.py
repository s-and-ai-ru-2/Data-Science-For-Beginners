"""Tests for R39-T053: Group-metric comparison — compare two approaches.

Covers:
  - Documented fixture: A=[1,0], B=[1,1,0,0] → both rate 0.5, different n.
  - Empty group raises EmptyGroupError (not rate 0).
  - Both implementations agree on identical inputs.
  - Deliberate wrong result makes the test fail.
"""

import unittest
from example import (
    outcome_rate,
    compare_groups,
    independent_calculation,
    EmptyGroupError,
    EXPECTED_RESULTS,
)


class TestDocumentedFixture(unittest.TestCase):
    """Group A [1,0] and B [1,1,0,0] both have rate 0.5 but different n."""

    def test_rate_a(self):
        r = outcome_rate([1, 0])
        self.assertAlmostEqual(r["rate"], 0.5)
        self.assertEqual(r["n"], 2)

    def test_rate_b(self):
        r = outcome_rate([1, 1, 0, 0])
        self.assertAlmostEqual(r["rate"], 0.5)
        self.assertEqual(r["n"], 4)

    def test_different_n(self):
        a = outcome_rate([1, 0])
        b = outcome_rate([1, 1, 0, 0])
        self.assertNotEqual(a["n"], b["n"])

    def test_rate_difference_zero(self):
        result = compare_groups([1, 0], [1, 1, 0, 0])
        self.assertAlmostEqual(result["rate_difference"], 0.0)


class TestEmptyGroup(unittest.TestCase):
    """An empty group is undefined, not rate 0."""

    def test_empty_raises(self):
        with self.assertRaises(EmptyGroupError):
            outcome_rate([])

    def test_empty_in_compare_raises(self):
        with self.assertRaises(EmptyGroupError):
            compare_groups([], [1, 0])

    def test_empty_in_independent_raises(self):
        with self.assertRaises(EmptyGroupError):
            independent_calculation([], [1, 0])


class TestTwoApproachesAgree(unittest.TestCase):
    """Direct and independent calculations must agree on identical inputs."""

    def test_documented_fixture(self):
        a = EXPECTED_RESULTS["group_a_outcomes"]
        b = EXPECTED_RESULTS["group_b_outcomes"]
        direct = compare_groups(a, b)
        indep = independent_calculation(a, b)
        self.assertAlmostEqual(
            direct["group_a"]["rate"], indep["rate_a"]
        )
        self.assertAlmostEqual(
            direct["group_b"]["rate"], indep["rate_b"]
        )
        self.assertAlmostEqual(
            direct["rate_difference"], indep["rate_difference"]
        )

    def test_unequal_rates(self):
        a = [1, 1, 1]  # rate = 1.0
        b = [0, 0, 0]  # rate = 0.0
        direct = compare_groups(a, b)
        indep = independent_calculation(a, b)
        self.assertAlmostEqual(direct["rate_difference"], 1.0)
        self.assertAlmostEqual(indep["rate_difference"], 1.0)


class TestExpectedResultTable(unittest.TestCase):
    """Cross-check against the explicit expected-result table."""

    def test_matches_expected(self):
        a = EXPECTED_RESULTS["group_a_outcomes"]
        b = EXPECTED_RESULTS["group_b_outcomes"]
        result = compare_groups(a, b)
        self.assertAlmostEqual(
            result["group_a"]["rate"],
            EXPECTED_RESULTS["expected_rate_a"],
        )
        self.assertAlmostEqual(
            result["group_b"]["rate"],
            EXPECTED_RESULTS["expected_rate_b"],
        )
        self.assertEqual(
            result["group_a"]["n"],
            EXPECTED_RESULTS["expected_n_a"],
        )
        self.assertEqual(
            result["group_b"]["n"],
            EXPECTED_RESULTS["expected_n_b"],
        )


class TestDeliberateWrongResult(unittest.TestCase):
    """A deliberately wrong result must make the test fail."""

    def test_wrong_rate_detected(self):
        """If rate were always 0 (a bug), this test would catch it."""
        r = outcome_rate([1, 0])
        self.assertNotEqual(r["rate"], 0.0)

    def test_all_ones_rate_is_one(self):
        r = outcome_rate([1, 1, 1])
        self.assertAlmostEqual(r["rate"], 1.0)
        # If rate returned 0 erroneously:
        self.assertNotAlmostEqual(r["rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
