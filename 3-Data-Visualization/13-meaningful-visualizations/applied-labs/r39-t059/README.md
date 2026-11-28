# Chart-Data Consistency Scenario Assessment (`R39-T059`)

> **SIMULATION / MOCK:** This local experiment uses small, synthetic Python label lists and standard-library checks only. It makes no claim about real-world model accuracy, real hardware speed, or cloud service behavior.

## What This Example Shows

The lesson warns against deceptive or misleading visualizations. One common source of chart bugs is when category labels, bar counts, and an aggregate total are computed from different slices of data. This example:

- Groups raw rows into sorted category `labels`, `counts`, and `total`.
- Supports filtering to selected categories (for example `["A", "B"]`).
- Runs `verify_chart_consistency(...)` to confirm that `labels`, `counts`, and `displayed_total` all match the exact same data slice.

## Exact Run Commands (Python Standard Library Only)

Run the worked example and applied-question checks:

```bash
python3 3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t059/example.py
```

Run the unit tests:

```bash
python3 -m unittest discover -s 3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t059 -p "test_*.py" -v
```

## Exact Fixtures and Expected Outputs

1. **Unfiltered fixture:**
   - **Input rows:** `["A", "A", "B", "C", "C", "C"]`
   - **Expected output:** `A=2`, `B=1`, `C=3`, `total=6`, `consistent=True`
2. **Filtered fixture (`["A", "B"]`):**
   - **Input rows:** `["A", "A", "B", "C", "C", "C"]`, filter `["A", "B"]`
   - **Expected output:** `A=2`, `B=1`, `total=3`, `consistent=True`

## Three Applied Questions (With Rationale & Executable Checks)

1. **Predict an output:** *What is the summary for rows `["A", "B", "B", "C"]` filtered to `["B", "C"]`?*
   - **Answer:** `B=2`, `C=1`, `total=3`.
   - **Rationale:** Filtering drops `"A"` and keeps `["B", "B", "C"]`, so counts are `[2, 1]` and the total (`3`) comes from the filtered slice.
   - **Executable check:** `check_q1_predict_output()` in `example.py` and `test_q1_predict_output_executable_check` in `test_example.py`.
2. **Diagnose a failure:** *After filtering `["A", "A", "B", "C", "C", "C"]` to `["A", "B"]`, a chart shows `A=2`, `B=1`, and `total=6`. What is wrong?*
   - **Answer:** The displayed total (`6`) is stale from before filtering, while labels and counts reflect the filtered slice (`3`).
   - **Rationale:** Mixing an unfiltered total with filtered bars misleads chart readers; all chart elements must use the same slice.
   - **Executable check:** `check_q2_diagnose_failure()` in `example.py` and `test_q2_diagnose_failure_executable_check` in `test_example.py`.
3. **Choose a boundary policy:** *How should missing or blank row labels (`None` or `""`) be handled?*
   - **Answer:** Reject with `ValueError` instead of grouping into `"other"`.
   - **Rationale:** Missing labels indicate uncleaned data; silently relabeling them as `"other"` hides data errors and distorts proportions, whereas failing fast enforces cleaning before charting. (Empty row lists `[]` return `total=0`, and unknown filter categories also raise `ValueError`.)
   - **Executable check:** `check_q3_boundary_policy()` in `example.py` and `test_q3_boundary_policy_executable_check` in `test_example.py`.
