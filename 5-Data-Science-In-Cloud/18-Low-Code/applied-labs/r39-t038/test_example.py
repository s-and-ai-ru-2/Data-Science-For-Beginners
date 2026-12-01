import unittest

from example import check_scenario


class TestScenarioRubric(unittest.TestCase):

    def setUp(self):
        self.valid = {
            "name": "Workspace dataset",
            "asset": "Fictional uploaded dataset",
            "threat": "Unauthorised access to the dataset",
            "control": "Require authenticated users and role permissions",
            "residual_risk": "A permitted account could be misused",
        }

    def test_complete_scenario_passes(self):
        self.assertEqual(check_scenario(self.valid)["status"], "PASS")

    def test_missing_asset_fails(self):
        scenario = dict(self.valid)
        scenario["asset"] = ""
        result = check_scenario(scenario)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("Missing required field: asset", result["issues"])

    def test_unrelated_control_needs_review(self):
        scenario = dict(self.valid)
        scenario["threat"] = "Unauthorised requests to a public endpoint"
        scenario["control"] = "Review dashboard colours weekly"
        self.assertEqual(check_scenario(scenario)["status"], "REVIEW")

    def test_whitespace_only_field_fails(self):
        scenario = dict(self.valid)
        scenario["residual_risk"] = "   "
        self.assertEqual(check_scenario(scenario)["status"], "FAIL")

    def test_non_dictionary_input_raises_error(self):
        with self.assertRaises(TypeError):
            check_scenario(None)


if __name__ == "__main__":
    unittest.main()
