"""Unit tests for the R39-T049 security-scenario rubric checker.

Run from the repository root:
python3 -m unittest discover -s 1-Introduction/01-defining-data-science/applied-labs/r39-t049 -p "test_*.py"
"""

import contextlib
import io
import re
import unittest
from pathlib import Path

import example

HERE = Path(__file__).resolve().parent
LAB_README = HERE / "README.md"
LESSON_README = HERE.parents[1] / "README.md"

# Hard-coded expected experiment numbers:
# (config, correct, total, false_flags, missed_flags)
EXPECTED_EXPERIMENT = [
    ("strict", 8, 12, 4, 0),
    ("normalized", 11, 12, 1, 0),
    ("lenient", 9, 12, 1, 2),
]


def complete_scenario():
    """Return a fresh copy of the first (complete) scenario."""
    return dict(example.SCENARIOS[0])


class NormalCase(unittest.TestCase):
    def test_complete_scenario_passes(self):
        result = example.check_scenario(complete_scenario())
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["reasons"], [])

    def test_all_three_scenarios_pass_in_every_config(self):
        for config in example.CONFIGURATIONS:
            for scenario in example.SCENARIOS:
                with self.subTest(config=config, name=scenario["name"]):
                    result = example.check_scenario(scenario, config)
                    self.assertEqual(result["status"], "PASS")

    def test_scenarios_are_labelled_fictional(self):
        self.assertEqual(len(example.SCENARIOS), 3)
        for scenario in example.SCENARIOS:
            self.assertTrue(scenario["name"].startswith("FICTIONAL"))


class FailureCase(unittest.TestCase):
    def test_missing_asset_fails(self):
        scenario = complete_scenario()
        del scenario["asset"]
        result = example.check_scenario(scenario)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("asset" in r for r in result["reasons"]))

    def test_blank_asset_fails(self):
        scenario = complete_scenario()
        scenario["asset"] = "  "
        result = example.check_scenario(scenario)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("asset" in r for r in result["reasons"]))


class FlagCase(unittest.TestCase):
    def test_unrelated_control_is_flagged(self):
        scenario = complete_scenario()  # threat: tampering
        scenario["control"] = "backup"
        result = example.check_scenario(scenario)
        self.assertEqual(result["status"], "FLAG")
        self.assertTrue(any("human review" in r for r in result["reasons"]))


class BoundaryCase(unittest.TestCase):
    def test_unknown_threat_is_flagged(self):
        scenario = complete_scenario()
        scenario["threat"] = "phishing"
        result = example.check_scenario(scenario)
        self.assertEqual(result["status"], "FLAG")
        self.assertTrue(any("unknown threat" in r for r in result["reasons"]))

    def test_extra_keys_are_ignored(self):
        scenario = complete_scenario()
        scenario["notes"] = "anything"
        scenario["score"] = 99
        self.assertEqual(example.check_scenario(scenario)["status"], "PASS")

    def test_non_dict_raises_type_error(self):
        for bad in (None, "asset", ["asset"], 42):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    example.check_scenario(bad)

    def test_unknown_config_raises_value_error(self):
        with self.assertRaises(ValueError):
            example.check_scenario(complete_scenario(), config="fuzzy")


class LessonLink(unittest.TestCase):
    def test_lesson_sections_are_real_headings(self):
        text = LESSON_README.read_text(encoding="utf-8")
        headings = {m.group(1).strip()
                    for m in re.finditer(r"^#{1,6}\s+(.+)$", text, re.M)}
        for scenario in example.SCENARIOS:
            with self.subTest(section=scenario["lesson_section"]):
                self.assertIn(scenario["lesson_section"], headings)

    def test_lesson_readme_links_to_applied_lab(self):
        text = LESSON_README.read_text(encoding="utf-8")
        self.assertIn("applied-labs/r39-t049/README.md", text)


class StructureOnly(unittest.TestCase):
    def test_explanation_quality_does_not_change_verdict(self):
        careful = complete_scenario()
        careful["residual_risk"] = (
            "A sensor may already be faulty before the checksum is "
            "computed, so a consistent but wrong reading can pass; we "
            "would cross-check against a second sensor.")
        sloppy = complete_scenario()
        sloppy["residual_risk"] = "idk"
        for config in example.CONFIGURATIONS:
            with self.subTest(config=config):
                self.assertEqual(example.check_scenario(careful, config),
                                 example.check_scenario(sloppy, config))


class Experiment(unittest.TestCase):
    def test_experiment_numbers(self):
        results = example.run_experiment()
        self.assertEqual(len(results), 3)
        actual = [(r["config"], r["correct"], r["total"],
                   r["false_flags"], r["missed_flags"]) for r in results]
        self.assertEqual(actual, EXPECTED_EXPERIMENT)

    def test_totals_add_up(self):
        for row in example.run_experiment():
            with self.subTest(config=row["config"]):
                self.assertEqual(row["total"], len(example.LABELLED_CASES))
                self.assertLessEqual(
                    row["correct"] + row["false_flags"] + row["missed_flags"],
                    row["total"])

    def test_experiment_is_deterministic(self):
        self.assertEqual(example.run_experiment(), example.run_experiment())


def printed_output():
    """Run example.main() and return everything it prints."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        example.main()
    return buffer.getvalue()


class RubricDemo(unittest.TestCase):
    def test_demo_has_pass_fail_flag(self):
        statuses = [example.check_scenario(s)["status"]
                    for _label, s, _expected in example.RUBRIC_DEMO]
        self.assertEqual(statuses, ["PASS", "FAIL", "FLAG"])
        for label, scenario, expected in example.RUBRIC_DEMO:
            with self.subTest(label=label):
                self.assertEqual(example.check_scenario(scenario)["status"],
                                 expected)

    def test_demo_variants_do_not_change_scenarios(self):
        self.assertIn("asset", example.SCENARIOS[1])
        self.assertEqual(example.SCENARIOS[0]["control"], "checksum")

    def test_printed_demo_verdicts(self):
        out = printed_output()
        self.assertIn("Rubric demo (derived from the scenarios above):", out)
        self.assertIn("- complete scenario: FICTIONAL: Office IoT "
                      "temperature feed\n  verdict: PASS (reasons: none)", out)
        self.assertIn("- asset removed: FICTIONAL: Stored post-purchase "
                      "survey table\n  verdict: FAIL (reasons: missing or "
                      "blank field: asset)", out)
        self.assertRegex(out, r"- mismatched control \(tampering \+ backup\)"
                              r": .*\n  verdict: FLAG \(reasons: control "
                              r"'backup' .*needs human review\)")


class Regression(unittest.TestCase):
    def test_lab_readme_table_matches_experiment(self):
        table = example.format_experiment_table(example.run_experiment())
        self.assertIn(table, LAB_README.read_text(encoding="utf-8"))

    def test_lab_readme_expected_output_matches_example(self):
        self.assertIn(printed_output(),
                      LAB_README.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
