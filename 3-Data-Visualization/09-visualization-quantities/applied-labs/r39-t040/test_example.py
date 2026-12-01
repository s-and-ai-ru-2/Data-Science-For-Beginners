import unittest

from example import summarize_categories, validate_summary


class TestCategorySummary(unittest.TestCase):

    def setUp(self):
        self.rows = ["A", "A", "B", "C", "C", "C"]

    # Question 1: Predict the output.
    def test_predict_full_output(self):
        result = summarize_categories(self.rows)
        self.assertEqual(result, {
            "labels": ["A", "B", "C"],
            "counts": [2, 1, 3],
            "total": 6,
        })
        self.assertTrue(validate_summary(result))

    def test_predict_filtered_output(self):
        result = summarize_categories(self.rows, ["A", "B"])
        self.assertEqual(result["counts"], [2, 1])
        self.assertEqual(result["total"], 3)

    # Question 2: Diagnose a failure.
    def test_diagnose_incorrect_total(self):
        incorrect = {
            "labels": ["A", "B", "C"],
            "counts": [2, 1, 3],
            "total": 7,
        }
        with self.assertRaisesRegex(ValueError, "Displayed total"):
            validate_summary(incorrect)

    def test_diagnose_missing_count(self):
        incorrect = {
            "labels": ["A", "B", "C"],
            "counts": [2, 1],
            "total": 3,
        }
        with self.assertRaisesRegex(ValueError, "exactly one count"):
            validate_summary(incorrect)

    # Question 3: Choose a boundary policy.
    def test_unknown_category_has_zero_count(self):
        result = summarize_categories(self.rows, ["A", "D"])
        self.assertEqual(result["labels"], ["A", "D"])
        self.assertEqual(result["counts"], [2, 0])
        self.assertEqual(result["total"], 2)

    def test_empty_input(self):
        result = summarize_categories([])
        self.assertEqual(result, {
            "labels": [],
            "counts": [],
            "total": 0,
        })

    def test_invalid_empty_label_fails(self):
        with self.assertRaises(ValueError):
            summarize_categories(["A", "", "B"])

    def test_non_list_input_fails(self):
        with self.assertRaises(TypeError):
            summarize_categories("AABCCC")


if __name__ == "__main__":
    unittest.main()
