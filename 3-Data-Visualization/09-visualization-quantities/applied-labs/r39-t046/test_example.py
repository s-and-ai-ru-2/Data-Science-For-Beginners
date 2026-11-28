"""Tests for the R39-T046 category summary example."""

import unittest

from example import check_consistency, summarize, summarize_baseline

FIXTURE = ["A", "A", "B", "C", "C", "C"]
EXPECTED_TOTAL = 6


class SummarizeTests(unittest.TestCase):
    def test_fixture(self):
        self.assertEqual(
            summarize(FIXTURE),
            {
                "labels": ["A", "B", "C"],
                "counts": [2, 1, 3],
                "total": EXPECTED_TOTAL,
            },
        )

    def test_filter(self):
        self.assertEqual(
            summarize(FIXTURE, include={"A", "B"}),
            {"labels": ["A", "B"], "counts": [2, 1], "total": 3},
        )

    def test_labels_are_sorted(self):
        result = summarize(["C", "A", "C", "B", "A", "C"])
        self.assertEqual(result["labels"], ["A", "B", "C"])
        self.assertEqual(result["counts"], [2, 1, 3])

    def test_equivalent_to_baseline(self):
        cases = [
            (FIXTURE, None),
            (FIXTURE, {"A", "B"}),
            ([], None),
            (FIXTURE, {"Z"}),
            (FIXTURE, set()),
            (["A"], None),
        ]
        for rows, include in cases:
            with self.subTest(rows=rows, include=include):
                self.assertEqual(
                    summarize(rows, include),
                    summarize_baseline(rows, include),
                )

    def test_boundaries(self):
        empty = {"labels": [], "counts": [], "total": 0}
        self.assertEqual(summarize([]), empty)
        self.assertEqual(summarize(FIXTURE, include={"Z"}), empty)
        self.assertEqual(summarize(FIXTURE, include=set()), empty)
        self.assertEqual(
            summarize(["A"]),
            {"labels": ["A"], "counts": [1], "total": 1},
        )

    def test_invalid_input(self):
        for function in (summarize, summarize_baseline):
            with self.subTest(function=function.__name__):
                with self.assertRaisesRegex(ValueError, "must be a string"):
                    function(["A", None])
                with self.assertRaisesRegex(ValueError, "not a string"):
                    function(FIXTURE, include="AB")


class CheckConsistencyTests(unittest.TestCase):
    def test_accepts_real_summary(self):
        self.assertTrue(check_consistency(summarize(FIXTURE)))

    def test_rejects_wrong_total(self):
        tampered = summarize(FIXTURE)
        tampered["total"] = 7
        self.assertFalse(check_consistency(tampered))

    def test_rejects_misaligned_counts(self):
        # The sum is still 6, so only the length check can catch this.
        tampered = summarize(FIXTURE)
        tampered["counts"] = [3, 3]
        self.assertFalse(check_consistency(tampered))


if __name__ == "__main__":
    unittest.main()
