## Summary (What Was Built)

Extended Lesson 20 ([`6-Data-Science-In-Wild/20-Real-World-Examples/README.md`](6-Data-Science-In-Wild/20-Real-World-Examples/README.md)) with a bounded local applied lab in [`6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t056/`](6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t056/README.md):

- `example.py`: Defines `THREAT_CONTROLS`, three fictional security scenarios (`SCENARIOS`) tied to Lesson 20 sections (*Data Science + Industry*, *Data Science + Research*, and *Data Science + Sustainability*), the single-function baseline `check_baseline()`, the extracted helper `has_missing_fields()`, and the refactored `check_scenario()`.
- `test_example.py`: Unit tests covering all three rubric outcomes (`"pass"`, `"fail"`, `"review"`), before/after equivalence across all fixtures and boundary cases, and a deliberate wrong-expectation test proving assertions fail on wrong outcomes.
- `README.md`: Applied lab guide with exact commands, expected output, scope, and limitations.
- `work/R39-T056/`: Evidence artifacts (`notes.md`, `inputs.json`, `expected.json`, `actual.json`, `versions.txt`, `run_log.txt`, and `check_results.py`). *(To be removed later from any upstream branch.)*

## Simulation / Mock Note

> **SIMULATION / MOCK:** All scenarios, threats, controls, and rubric outputs use small local Python standard-library fixtures only. No real cloud service, hardware device, network call, or trained model is used or claimed. Automated checks verify structural rubric rules only; a human reviewer judges the `residual_risk` explanation.

## How to Run the Checks

From the repository root:

```bash
python3 6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t056/example.py
python3 -m unittest discover -s 6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t056 -p "test_*.py" -v
python3 work/R39-T056/check_results.py
```

## Before / After Equivalence Proof

- `check_baseline(scenario)` implements field validation and threat-control matching in one function.
- `check_scenario(scenario)` extracts missing/blank field validation into `has_missing_fields(scenario)` while keeping the exact same `"pass"` / `"fail"` / `"review"` contract.
- Both `test_baseline_equals_refactored_on_all_fixtures` and `test_has_missing_fields_and_boundary_equivalence` assert `check_baseline(s) == check_scenario(s)` across all 3 main fixtures and boundary cases, and `work/R39-T056/actual.json` matches `work/R39-T056/expected.json` (`check_results.py` exits `0`).

## Test Output

```text
test_baseline_equals_refactored_on_all_fixtures (test_example.TestSecurityScenarioRubric.test_baseline_equals_refactored_on_all_fixtures)
Prove check_baseline() and check_scenario() match on every fixture. ... ok
test_deliberate_wrong_expectation_fails (test_example.TestSecurityScenarioRubric.test_deliberate_wrong_expectation_fails)
Prove that asserting a wrong outcome makes a test assertion fail. ... ok
test_expected_outcomes_for_three_fixtures (test_example.TestSecurityScenarioRubric.test_expected_outcomes_for_three_fixtures)
Check all three rubric outcomes: pass, fail, and review. ... ok
test_has_missing_fields_and_boundary_equivalence (test_example.TestSecurityScenarioRubric.test_has_missing_fields_and_boundary_equivalence)
Verify extracted helper behavior and boundary cases. ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

Refs #1
