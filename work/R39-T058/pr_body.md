## What I Built

Extended `1-Introduction/04-stats-and-probability/README.md` with a bounded local applied lab (`R39-T058`) demonstrating histogram boundary accounting using the Python standard library only:

- `1-Introduction/04-stats-and-probability/applied-labs/r39-t058/example.py`: counts values into ordered half-open bins `[a, b)` with a right-inclusive final bin `[a, b]`, reports out-of-range values (`below` / `above`) separately, verifies `sum(counts) + outside_count == total_values`, and compares three bin-layout configurations using exact correctness and deterministic boundary comparison counts.
- `1-Introduction/04-stats-and-probability/applied-labs/r39-t058/test_example.py`: 11 unit tests covering the exact worked fixture, internal/final boundary edges, outside values, empty input, single bin, invalid edge errors, three-configuration comparison, and a deliberate wrong-result assertion check.
- `1-Introduction/04-stats-and-probability/applied-labs/r39-t058/README.md`: exact fixture, run commands, expected outputs, and trade-off summary.
- `1-Introduction/04-stats-and-probability/README.md`: short linked section pointing to the new applied lab with scope and limitations.
- `work/R39-T058/`: lesson notes, saved `inputs.json`, `expected.json`, `actual.json`, `versions.txt`, `run_log.txt`, and `check_results.py`.

## Simulation / Mock Note

**SIMULATION / MOCK:** This experiment uses small synthetic Python lists and deterministic comparison counts only. It does not load real-world datasets, train models, or make any claims about real-world model accuracy, real hardware speed, or cloud behavior.

## How to Run the Checks

```bash
python3 1-Introduction/04-stats-and-probability/applied-labs/r39-t058/example.py
python3 -m unittest discover -s 1-Introduction/04-stats-and-probability/applied-labs/r39-t058 -p "test_*.py" -v
python3 work/R39-T058/check_results.py
```

## Worked Example

- **Fixture:** `edges = [0, 10, 20]`, `values = [0, 9, 10, 20]`
- **Expected & actual output:** `counts = [2, 2]`, `below = []`, `above = []`, `outside_count = 0`, `accounting_ok = True`
- **Outside-range fixture:** `edges = [0, 10, 20]`, `values = [-1, 0, 9, 10, 20, 21]` -> `counts = [2, 2]`, `below = [-1]`, `above = [21]`, `outside_count = 2`

## Three-Configuration Comparison

Fixed input values `[0, 3, 9, 10, 14, 20, -2, 25]`:

| Configuration | Bins | Counts | Outside | Comparisons | Correct |
|---|---:|---|---:|---:|:---:|
| Coarse (`[0, 10, 20]`) | 2 | `[3, 3]` | 2 | 21 | Yes |
| Medium (`[0, 5, 10, 15, 20]`) | 4 | `[2, 1, 2, 1]` | 2 | 28 | Yes |
| Fine (`[0, 2, 4, ..., 20]`) | 10 | `[1, 1, 0, 0, 1, 1, 0, 1, 0, 1]` | 2 | 46 | Yes |

Trade-off: Using more bins gives finer detail across `[0, 20]`, while linear bin scanning requires more boundary comparisons per in-range value.

## Test Output

```text
test_boundary_edges_half_open_and_final_right_inclusive (test_example.TestHistogramBoundaryAccounting.test_boundary_edges_half_open_and_final_right_inclusive) ... ok
test_deliberate_wrong_result_fails_assertion (test_example.TestHistogramBoundaryAccounting.test_deliberate_wrong_result_fails_assertion) ... ok
test_duplicate_edges_raise_value_error (test_example.TestHistogramBoundaryAccounting.test_duplicate_edges_raise_value_error) ... ok
test_empty_values_returns_zero_counts (test_example.TestHistogramBoundaryAccounting.test_empty_values_returns_zero_counts) ... ok
test_exact_worked_fixture_regression (test_example.TestHistogramBoundaryAccounting.test_exact_worked_fixture_regression) ... ok
test_fewer_than_two_edges_raise_value_error (test_example.TestHistogramBoundaryAccounting.test_fewer_than_two_edges_raise_value_error) ... ok
test_nan_value_or_edge_raises_value_error (test_example.TestHistogramBoundaryAccounting.test_nan_value_or_edge_raises_value_error) ... ok
test_outside_values_reported_separately (test_example.TestHistogramBoundaryAccounting.test_outside_values_reported_separately) ... ok
test_single_bin_is_fully_inclusive (test_example.TestHistogramBoundaryAccounting.test_single_bin_is_fully_inclusive) ... ok
test_three_config_comparison_correctness_and_tradeoff (test_example.TestHistogramBoundaryAccounting.test_three_config_comparison_correctness_and_tradeoff) ... ok
test_unsorted_edges_raise_value_error (test_example.TestHistogramBoundaryAccounting.test_unsorted_edges_raise_value_error) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.000s

OK
```

Refs #3
