## What I Built

Extended `3-Data-Visualization/09-visualization-quantities/README.md` with a minimal runnable applied lab (`R39-T060`) demonstrating chart-data consistency using the Python standard library only:

- `3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t060/example.py`: minimal category summary (`summarize_categories`) with optional filtering (`selected_categories`), built-in `verify_chart_consistency` check confirming labels, counts, and total come from the exact same slice, and public input/output concept mappings in comments.
- `3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t060/test_example.py`: 10 unit tests covering the exact unfiltered and filtered fixtures, empty rows, single category, unknown filter category, empty filter list, blank/missing row labels, mismatched labels/counts, stale total detection, and a deliberate wrong-result assertion check.
- `3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t060/README.md`: exact fixtures, run commands, expected outputs, and input/output-to-concept table.
- `3-Data-Visualization/09-visualization-quantities/README.md`: short linked section pointing to the new applied lab with scope and limitations.
- `work/R39-T060/`: lesson notes, saved `inputs.json`, `expected.json`, `actual.json`, `versions.txt`, `run_log.txt`, and `check_results.py`.

## Simulation / Mock Note

**SIMULATION / MOCK:** This example uses tiny synthetic Python lists and standard-library checks only. It does not load real-world datasets, render charts, train models, or make claims about real-world model accuracy, real hardware speed, or cloud behavior.

## How to Run the Checks

```bash
python3 3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t060/example.py
python3 -m unittest discover -s 3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t060 -p "test_*.py" -v
python3 work/R39-T060/check_results.py
```

## Worked Example

- **Unfiltered fixture:** `rows = ["A", "A", "B", "C", "C", "C"]` -> `labels = ["A", "B", "C"]`, `counts = [2, 1, 3]` (`A=2, B=1, C=3`), `total = 6`, `consistent = True`
- **Filtered fixture (`["A", "B"]`):** `labels = ["A", "B"]`, `counts = [2, 1]`, `total = 3`, `consistent = True`

## Input / Output to Lesson Concept Table

| Name | Role | Lesson Concept Connection |
|---|---|---|
| `rows` | Public input | Raw ungrouped records (like rows in `birds.csv`) before counting quantities. |
| `selected_categories` | Public input | Filtering records to chosen categories before plotting, as shown in the lesson. |
| `labels` | Public output | Category names displayed along the bar-chart axis. |
| `counts` | Public output | Grouped quantity values (bar lengths) matching each category label. |
| `total` | Public output | Aggregate quantity summed across the active filtered slice. |
| `consistent` | Public output | Honest-chart verification that labels, counts, and total come from the same slice. |

## Test Output

```text
test_blank_or_missing_row_raises_value_error (test_example.TestMinimalQuantitiesSummary.test_blank_or_missing_row_raises_value_error) ... ok
test_deliberate_wrong_result_fails_assertion (test_example.TestMinimalQuantitiesSummary.test_deliberate_wrong_result_fails_assertion) ... ok
test_empty_filter_list_raises_value_error (test_example.TestMinimalQuantitiesSummary.test_empty_filter_list_raises_value_error) ... ok
test_empty_rows_boundary (test_example.TestMinimalQuantitiesSummary.test_empty_rows_boundary) ... ok
test_exact_filtered_fixture_regression (test_example.TestMinimalQuantitiesSummary.test_exact_filtered_fixture_regression) ... ok
test_exact_worked_fixture_regression (test_example.TestMinimalQuantitiesSummary.test_exact_worked_fixture_regression) ... ok
test_mismatched_labels_and_counts_detected (test_example.TestMinimalQuantitiesSummary.test_mismatched_labels_and_counts_detected) ... ok
test_one_category_only_boundary (test_example.TestMinimalQuantitiesSummary.test_one_category_only_boundary) ... ok
test_stale_total_detected (test_example.TestMinimalQuantitiesSummary.test_stale_total_detected) ... ok
test_unknown_category_in_filter_raises_value_error (test_example.TestMinimalQuantitiesSummary.test_unknown_category_in_filter_raises_value_error) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.000s

OK
```

Refs #5
