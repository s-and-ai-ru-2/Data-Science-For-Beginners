import unittest

from example import summarize_categories


class TestCategorySummary(unittest.TestCase):

    def setUp(self):
        self.rows = ["A", "A", "B", "C", "C", "C"]

    def test_full_summary(self):
        result = summarize_categories(self.rows)
        self.assertEqual(result["labels"], ["A", "B", "C"])
        self.assertEqual(result["counts"], [2, 1, 3])
        self.assertEqual(result["total"], 6)

    def test_filter_to_a_and_b(self):
        result = summarize_categories(self.rows, ["A", "B"])
        self.assertEqual(result["labels"], ["A", "B"])
        self.assertEqual(result["counts"], [2, 1])
        self.assertEqual(result["total"], 3)

    def test_empty_input(self):
        result = summarize_categories([])
        self.assertEqual(result["labels"], [])
        self.assertEqual(result["counts"], [])
        self.assertEqual(result["total"], 0)

    def test_unknown_category_has_zero_count(self):
        result = summarize_categories(self.rows, ["A", "D"])
        self.assertEqual(result["labels"], ["A", "D"])
        self.assertEqual(result["counts"], [2, 0])
        self.assertEqual(result["total"], 2)

    def test_invalid_row_fails(self):
        with self.assertRaises(ValueError):
            summarize_categories(["A", "", "B"])

    def test_non_list_input_fails(self):
        with self.assertRaises(TypeError):
            summarize_categories("AABCCC")


if __name__ == "__main__":
    unittest.main()
