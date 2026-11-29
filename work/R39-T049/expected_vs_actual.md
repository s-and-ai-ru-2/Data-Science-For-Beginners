# R39-T049: expected vs actual

## Unit tests (from test_run.txt)

| test class | test | expected | actual |
| --- | --- | --- | --- |
| BoundaryCase | test_extra_keys_are_ignored | ok | ok |
| BoundaryCase | test_non_dict_raises_type_error | ok | ok |
| BoundaryCase | test_unknown_config_raises_value_error | ok | ok |
| BoundaryCase | test_unknown_threat_is_flagged | ok | ok |
| Experiment | test_experiment_is_deterministic | ok | ok |
| Experiment | test_experiment_numbers | ok | ok |
| Experiment | test_totals_add_up | ok | ok |
| FailureCase | test_blank_asset_fails | ok | ok |
| FailureCase | test_missing_asset_fails | ok | ok |
| FlagCase | test_unrelated_control_is_flagged | ok | ok |
| LessonLink | test_lesson_readme_links_to_applied_lab | ok | ok |
| LessonLink | test_lesson_sections_are_real_headings | ok | ok |
| NormalCase | test_all_three_scenarios_pass_in_every_config | ok | ok |
| NormalCase | test_complete_scenario_passes | ok | ok |
| NormalCase | test_scenarios_are_labelled_fictional | ok | ok |
| Regression | test_lab_readme_expected_output_matches_example | ok | ok |
| Regression | test_lab_readme_table_matches_experiment | ok | ok |
| RubricDemo | test_demo_has_pass_fail_flag | ok | ok |
| RubricDemo | test_demo_variants_do_not_change_scenarios | ok | ok |
| RubricDemo | test_printed_demo_verdicts | ok | ok |
| StructureOnly | test_explanation_quality_does_not_change_verdict | ok | ok |

Total: 21 tests.

## Three scenarios (config `normalized`)

| scenario | lesson section | expected | actual | reasons |
| --- | --- | --- | --- | --- |
| FICTIONAL: Office IoT temperature feed | Where to get Data | PASS | PASS | none |
| FICTIONAL: Stored post-purchase survey table | What you can do with Data | PASS | PASS | none |
| FICTIONAL: Online course quiz scores | Digitalization and Digital Transformation | PASS | PASS | none |

## Rubric demo (printed by example.py)

| variant | scenario | expected | actual | reasons |
| --- | --- | --- | --- | --- |
| complete scenario | FICTIONAL: Office IoT temperature feed | PASS | PASS | none |
| asset removed | FICTIONAL: Stored post-purchase survey table | FAIL | FAIL | missing or blank field: asset |
| mismatched control (tampering + backup) | FICTIONAL: Office IoT temperature feed | FLAG | FLAG | control 'backup' is not an allowed control for threat 'tampering' (config 'normalized'): needs human review |

## Labelled cases per configuration

| case | expected | strict | normalized | lenient |
| --- | --- | --- | --- | --- |
| C01 exact checksum | PASS | PASS | PASS | PASS |
| C02 missing asset | FAIL | FAIL | FAIL | FAIL |
| C03 blank asset | FAIL | FAIL | FAIL | FAIL |
| C04 'Access Control' capitalised | PASS | **FLAG** (wrong) | PASS | PASS |
| C05 'TLS encryption' | PASS | **FLAG** (wrong) | PASS | PASS |
| C06 'Hash check' | PASS | **FLAG** (wrong) | PASS | **FLAG** (wrong) |
| C07 'SHA-256 checksum' | PASS | **FLAG** (wrong) | **FLAG** (wrong) | PASS |
| C08 'no backup' (negated) | FLAG | FLAG | FLAG | **PASS** (wrong) |
| C09 backup for data leak | FLAG | FLAG | FLAG | FLAG |
| C10 missing residual_risk | FAIL | FAIL | FAIL | FAIL |
| C11 'without encryption' (negated) | FLAG | FLAG | FLAG | **PASS** (wrong) |
| C12 unknown threat | FLAG | FLAG | FLAG | FLAG |

## Rubric spot checks

| input | expected | actual |
| --- | --- | --- |
| complete scenario | PASS | PASS: no reasons |
| asset removed | FAIL | FAIL: missing or blank field: asset |
| asset = '  ' | FAIL | FAIL: missing or blank field: asset |
| tampering + control 'backup' | FLAG | FLAG: control 'backup' is not an allowed control for threat 'tampering' (config 'normalized'): needs human review |
| unknown threat 'phishing' | FLAG | FLAG: unknown threat type 'phishing': needs human review |
| extra key 'notes' | PASS | PASS: no reasons |
| non-dict input | TypeError | TypeError: scenario must be a dict |
