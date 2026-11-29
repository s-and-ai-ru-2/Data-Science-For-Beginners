"""Unit tests for the R39-T050 security-scenario rubric (example.py).

Run from the repository root:
python3 -m unittest discover -s 5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t050 -p "test_*.py"
"""

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import example  # noqa: E402  (import after sys.path change)

EXAMPLE_PATH = os.path.join(HERE, "example.py")
LAB_README = os.path.join(HERE, "README.md")
LESSON_README = os.path.join(HERE, "..", "..", "README.md")
COMMAND = ("python3 5-Data-Science-In-Cloud/18-Low-Code/applied-labs/"
           "r39-t050/example.py")


def read_text(path):
    """Return the text of a UTF-8 file."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def lesson_headings():
    """Return the set of heading texts (without #) in the lesson README."""
    headings = set()
    for line in read_text(LESSON_README).splitlines():
        if line.startswith("#"):
            headings.add(line.lstrip("#").strip())
    return headings


def complete():
    """Return a fresh copy of the complete scenario."""
    return dict(example.SCENARIOS[0])


class NormalTests(unittest.TestCase):
    def test_complete_scenario_passes_without_reasons(self):
        self.assertEqual(example.check_scenario(complete()), ("PASS", []))

    def test_all_three_scenarios_pass(self):
        self.assertEqual(len(example.SCENARIOS), 3)
        for scenario in example.SCENARIOS:
            self.assertEqual(example.check_scenario(scenario)[0], "PASS")

    def test_scenarios_are_labelled_fictional(self):
        for scenario in example.SCENARIOS:
            self.assertIn("FICTIONAL", scenario["name"])
            self.assertIn("SIMULATED", scenario["residual_risk"])


class FailureTests(unittest.TestCase):
    def test_missing_asset_fails_and_mentions_asset(self):
        status, reasons = example.check_scenario(
            example.without_field(complete(), "asset"))
        self.assertEqual(status, "FAIL")
        self.assertTrue(any("asset" in reason for reason in reasons))

    def test_blank_asset_fails(self):
        for blank in ("", "   ", "\t\n"):
            status, reasons = example.check_scenario(
                example.with_field(complete(), "asset", blank))
            self.assertEqual(status, "FAIL")
            self.assertEqual(reasons, ["missing or blank field: asset"])

    def test_each_required_field_is_required(self):
        for field in example.REQUIRED_FIELDS:
            status, reasons = example.check_scenario(
                example.without_field(complete(), field))
            self.assertEqual(status, "FAIL", field)
            self.assertEqual(reasons, ["missing or blank field: " + field])

    def test_non_string_value_counts_as_blank(self):
        status, _ = example.check_scenario(
            example.with_field(complete(), "asset", None))
        self.assertEqual(status, "FAIL")


class FlagTests(unittest.TestCase):
    def test_mismatched_control_is_flagged_for_human_review(self):
        status, reasons = example.check_scenario(
            example.with_field(complete(), "control", "key rotation"))
        self.assertEqual(status, "FLAG")
        self.assertEqual(len(reasons), 1)
        self.assertIn("human review", reasons[0])

    def test_unknown_threat_is_flagged(self):
        status, reasons = example.check_scenario(
            example.with_field(complete(), "threat", "model theft"))
        self.assertEqual(status, "FLAG")
        self.assertIn("unknown threat", reasons[0])
        self.assertIn("human review", reasons[0])


class BoundaryTests(unittest.TestCase):
    def test_extra_keys_are_ignored(self):
        scenario = complete()
        scenario["notes"] = "anything"
        scenario["score"] = 10
        self.assertEqual(example.check_scenario(scenario), ("PASS", []))

    def test_non_dict_input_raises_type_error(self):
        for bad in (None, "scenario", ["asset"], 42):
            with self.assertRaises(TypeError):
                example.check_scenario(bad)

    def test_case_and_padding_are_ignored(self):
        scenario = example.with_field(complete(), "threat",
                                      "  Data Exposure ")
        scenario = example.with_field(scenario, "control", "ACCESS CONTROL")
        self.assertEqual(example.check_scenario(scenario), ("PASS", []))

    def test_whitespace_only_control_fails(self):
        status, reasons = example.check_scenario(
            example.with_field(complete(), "control", "  \t "))
        self.assertEqual(status, "FAIL")
        self.assertEqual(reasons, ["missing or blank field: control"])

    def test_input_is_not_modified(self):
        scenario = complete()
        before = dict(scenario)
        example.check_scenario(scenario)
        self.assertEqual(scenario, before)


class LessonLinkTests(unittest.TestCase):
    def test_every_lesson_section_is_a_real_heading(self):
        headings = lesson_headings()
        for scenario in example.SCENARIOS:
            self.assertIn(scenario["lesson_section"], headings)

    def test_lesson_readme_links_to_lab_and_shows_command(self):
        text = read_text(LESSON_README)
        self.assertIn("## Applied example (R39-T050)", text)
        self.assertIn("(applied-labs/r39-t050/README.md)", text)
        self.assertIn(COMMAND, text)

    def test_lesson_readme_answers_match_example(self):
        text = read_text(LESSON_README)
        answers = [q["check"]() for q in example.APPLIED_QUESTIONS]
        self.assertIn("Q1 `" + str(answers[0]) + "`", text)
        self.assertIn("Q2 `" + str(answers[1]) + "`", text)
        self.assertIn("Q3 `" + str(answers[2]) + "`", text)
        verdicts = [example.check_scenario(s)[0]
                    for _, s in example.RUBRIC_DEMO]
        self.assertIn(", ".join("`" + v + "`" for v in verdicts), text)

    def test_lab_readme_shows_command(self):
        self.assertIn(COMMAND, read_text(LAB_README))


class StructureOnlyTests(unittest.TestCase):
    def test_different_explanation_text_gives_same_verdict(self):
        for scenario in example.SCENARIOS:
            reworded = dict(scenario)
            reworded["name"] = "a completely different title"
            reworded["asset"] = "x"
            reworded["residual_risk"] = "short, weak or wrong explanation"
            self.assertEqual(example.check_scenario(reworded),
                             example.check_scenario(scenario))


class RubricDemoTests(unittest.TestCase):
    def test_demo_verdicts_in_order(self):
        verdicts = [example.check_scenario(s)[0]
                    for _, s in example.RUBRIC_DEMO]
        self.assertEqual(verdicts, ["PASS", "FAIL", "FLAG"])

    def test_demo_does_not_change_original(self):
        self.assertIn("asset", example.SCENARIOS[0])
        self.assertEqual(example.SCENARIOS[0]["control"], "access control")


class AppliedQuestionTests(unittest.TestCase):
    def test_three_questions_with_expected_kinds(self):
        kinds = [q["kind"] for q in example.APPLIED_QUESTIONS]
        ids = [q["id"] for q in example.APPLIED_QUESTIONS]
        self.assertEqual(kinds, ["predict", "diagnose", "boundary"])
        self.assertEqual(ids, ["Q1", "Q2", "Q3"])

    def test_computed_answer_equals_expected_answer(self):
        for question in example.APPLIED_QUESTIONS:
            with self.subTest(question=question["id"]):
                self.assertEqual(question["check"](),
                                 question["expected_answer"])

    def test_each_question_has_rationale(self):
        for question in example.APPLIED_QUESTIONS:
            self.assertTrue(question["question"].strip())
            self.assertTrue(question["rationale"].strip())

    def test_q1_value(self):
        self.assertEqual(example.q1_check(), "FLAG")

    def test_q2_value(self):
        self.assertEqual(example.q2_check(), "asset")

    def test_q3_value(self):
        self.assertEqual(example.q3_check(), ("FAIL", "PASS", "FLAG"))


class RegressionTests(unittest.TestCase):
    def test_lab_readme_expected_output_matches_real_output(self):
        text = read_text(LAB_README)
        start = text.index("<!-- expected-output:start -->")
        end = text.index("<!-- expected-output:end -->")
        block = text[start:end].split("```text\n", 1)[1]
        expected = block.rsplit("```", 1)[0]
        result = subprocess.run([sys.executable, EXAMPLE_PATH],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)


if __name__ == "__main__":
    unittest.main()
