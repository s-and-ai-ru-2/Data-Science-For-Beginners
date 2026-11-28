## Summary (What Was Built)

Extended Lesson 16 ([`4-Data-Science-Lifecycle/16-communication/README.md`](4-Data-Science-Lifecycle/16-communication/README.md)) with a bounded local applied lab in [`4-Data-Science-Lifecycle/16-communication/applied-labs/r39-t057/`](4-Data-Science-Lifecycle/16-communication/applied-labs/r39-t057/README.md):

- `example.py`: Defines `SAMPLE_ROWS` (`["A", "A", "B", "C", "C", "C"]`), `SAMPLE_FILTER` (`["A", "B"]`), `build_category_summary()`, `find_consistency_errors()`, and `is_consistent()` using only the Python 3 standard library.
- `test_example.py`: Runs the exact worked example as a regression test, plus boundary cases (empty rows, single category, unknown filter categories), inconsistency-detection failure cases (mismatched labels, stale totals, length mismatches), and a deliberate wrong-result assertion check.
- `README.md`: Applied lab guide with the worked input-to-output walkthrough, exact commands, expected output, and scope/limitations.
- `work/R39-T057/`: Evidence artifacts (`notes.md`, `inputs.json`, `expected.json`, `actual.json`, `versions.txt`, `run_log.txt`, `check_results.py`, and `pr_body.md`). *(To be removed later from any upstream branch.)*

## Simulation / Mock Note

> **SIMULATION / MOCK:** All category rows and counts are small fictional local fixtures running with the Python 3 standard library only. No real database, cloud service, hardware device, or trained model is used or claimed.

## Worked Input-to-Output Example

1. Unfiltered input `["A", "A", "B", "C", "C", "C"]` → `labels=["A", "B", "C"]`, `counts=[2, 1, 3]`, `by_category={"A": 2, "B": 1, "C": 3}`, `total=6`, `is_consistent=True`.
2. Filtered input `selected_categories=["A", "B"]` → `labels=["A", "B"]`, `counts=[2, 1]`, `by_category={"A": 2, "B": 1}`, `total=3`, `is_consistent=True`.

## How to Run the Checks

From the repository root:

```bash
python3 4-Data-Science-Lifecycle/16-communication/applied-labs/r39-t057/example.py
python3 -m unittest discover -s 4-Data-Science-Lifecycle/16-communication/applied-labs/r39-t057 -p "test_*.py" -v
python3 work/R39-T057/check_results.py
```

## Test Output

```text
test_boundary_cases (test_example.TestChartDataConsistency.test_boundary_cases)
Check empty rows, single-category rows, and unknown filter categories. ... ok
test_deliberate_wrong_result_fails (test_example.TestChartDataConsistency.test_deliberate_wrong_result_fails)
Prove that asserting a wrong total causes a test assertion failure. ... ok
test_failure_cases_detect_inconsistent_summaries (test_example.TestChartDataConsistency.test_failure_cases_detect_inconsistent_summaries)
Ensure mismatched labels, stale totals, or bad counts are caught. ... ok
test_worked_example_regression (test_example.TestChartDataConsistency.test_worked_example_regression)
Run the exact worked example as a regression test. ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

Refs #2
