## What I Built

Extended `3-Data-Visualization/13-meaningful-visualizations/README.md` with a bounded local applied lab (`R39-T059`) demonstrating chart-data consistency using the Python standard library only:

- `3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t059/example.py`: builds a deterministic category summary (`labels`, `counts`, `total`) with optional category filtering, verifies via `verify_chart_consistency` that labels, counts, and displayed total come from the exact same data slice, and provides executable checks for three applied questions.
- `3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t059/test_example.py`: 10 unit tests covering the exact worked and filtered fixtures, empty rows, missing/blank labels, unknown/empty filters, label-count mismatch detection, all three applied-question checks, and a deliberate wrong-result assertion check.
- `3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t059/README.md`: exact fixtures, run commands, expected outputs, and applied questions with rationales.
- `3-Data-Visualization/13-meaningful-visualizations/README.md`: short linked section pointing to the new applied lab with scope and limitations.
- `work/R39-T059/`: lesson notes, saved `inputs.json`, `expected.json`, `actual.json`, `versions.txt`, `run_log.txt`, and `check_results.py`.

## Simulation / Mock Note

**SIMULATION / MOCK:** This experiment uses small synthetic Python label lists and standard-library checks only. It does not load real-world datasets, render graphics, train models, or make claims about real-world model accuracy, real hardware speed, or cloud behavior.

## How to Run the Checks

```bash
python3 3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t059/example.py
python3 -m unittest discover -s 3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t059 -p "test_*.py" -v
python3 work/R39-T059/check_results.py
```

## Worked Example

- **Unfiltered fixture:** `rows = ["A", "A", "B", "C", "C", "C"]` -> `labels = ["A", "B", "C"]`, `counts = [2, 1, 3]` (`A=2, B=1, C=3`), `total = 6`, `consistent = True`
- **Filtered fixture (`["A", "B"]`):** `labels = ["A", "B"]`, `counts = [2, 1]`, `total = 3`, `consistent = True`

## Three Applied Questions

1. **Predict an output:** *What is the summary for rows `["A", "B", "B", "C"]` filtered to `["B", "C"]`?*  
   - **Answer & Rationale:** `B=2, C=1, total=3`, because filtering drops `"A"` before counting and summing.  
   - **Executable check:** `check_q1_predict_output()` -> `Check OK: True`.
2. **Diagnose a failure:** *After filtering `["A", "A", "B", "C", "C", "C"]` to `["A", "B"]`, a chart shows `A=2, B=1` but `total=6`. What failed?*  
   - **Answer & Rationale:** `displayed_total` (`6`) is stale from before filtering while labels/counts sum to `3`, breaking chart-data consistency.  
   - **Executable check:** `check_q2_diagnose_failure()` -> `Check OK: True`.
3. **Choose a boundary policy:** *What should happen when a row has a missing or blank label (`None` or `""`)?*  
   - **Answer & Rationale:** Reject with `ValueError` instead of grouping under `"other"`, because silently hiding missing labels conceals uncleaned data and distorts proportions.  
   - **Executable check:** `check_q3_boundary_policy()` -> `Check OK: True`.

## Test Output

```text
test_deliberate_wrong_result_fails_assertion (test_example.TestChartDataConsistency.test_deliberate_wrong_result_fails_assertion) ... ok
test_empty_rows_boundary_returns_zero_total (test_example.TestChartDataConsistency.test_empty_rows_boundary_returns_zero_total) ... ok
test_exact_filtered_fixture_regression (test_example.TestChartDataConsistency.test_exact_filtered_fixture_regression) ... ok
test_exact_worked_fixture_regression (test_example.TestChartDataConsistency.test_exact_worked_fixture_regression) ... ok
test_missing_or_blank_label_raises_value_error (test_example.TestChartDataConsistency.test_missing_or_blank_label_raises_value_error) ... ok
test_q1_predict_output_executable_check (test_example.TestChartDataConsistency.test_q1_predict_output_executable_check) ... ok
test_q2_diagnose_failure_executable_check (test_example.TestChartDataConsistency.test_q2_diagnose_failure_executable_check) ... ok
test_q3_boundary_policy_executable_check (test_example.TestChartDataConsistency.test_q3_boundary_policy_executable_check) ... ok
test_unknown_or_empty_filter_raises_value_error (test_example.TestChartDataConsistency.test_unknown_or_empty_filter_raises_value_error) ... ok
test_verify_chart_consistency_catches_label_and_count_mismatch (test_example.TestChartDataConsistency.test_verify_chart_consistency_catches_label_and_count_mismatch) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.000s

OK
```

Refs #4
