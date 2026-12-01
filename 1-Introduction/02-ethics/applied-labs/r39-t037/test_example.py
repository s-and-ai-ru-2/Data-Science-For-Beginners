import unittest
from contextlib import redirect_stdout
from io import StringIO

from example import format_summary, main, summarize_outcomes


class TestOutcomeSummary(unittest.TestCase):
    def test_group_a(self):
        self.assertEqual(
            summarize_outcomes([1, 0]),
            {"successes": 1, "n": 2, "rate": 0.5},
        )

    def test_group_b(self):
        self.assertEqual(
            summarize_outcomes([1, 1, 0, 0]),
            {"successes": 2, "n": 4, "rate": 0.5},
        )

    def test_empty_group_is_undefined(self):
        result = summarize_outcomes([])
        self.assertEqual(result["successes"], 0)
        self.assertEqual(result["n"], 0)
        self.assertIsNone(result["rate"])
        self.assertIn("rate=undefined", format_summary("Empty", []))

    def test_invalid_outcome_is_rejected(self):
        with self.assertRaises(ValueError):
            summarize_outcomes([1, 2, 0])

    def test_exact_example_output(self):
        output = StringIO()
        with redirect_stdout(output):
            main()

        self.assertEqual(
            output.getvalue(),
            "Group A: successes=1, n=2, rate=0.50\n"
            "Group B: successes=2, n=4, rate=0.50\n"
            "Group Empty: successes=0, n=0, rate=undefined\n"
            "Interpretation: Equal observed rates do not establish "
            "equal population outcomes or causation.\n",
        )


if __name__ == "__main__":
    unittest.main()
