# Applied Lab R39-T057: Chart-Data Consistency Worked Example (SIMULATION / MOCK)

This folder holds a bounded, Python-standard-library-only worked example for Lesson 16 ([The Data Science Lifecycle: Communication](../../README.md)).

> **SIMULATION / MOCK:** All category rows and counts are small fictional local fixtures. No real database, spreadsheet service, cloud API, hardware device, or trained model is used.

## Files

- [example.py](./example.py) — defines `SAMPLE_ROWS`, `SAMPLE_FILTER`, `build_category_summary()`, `find_consistency_errors()`, and `is_consistent()`.
- [test_example.py](./test_example.py) — regression test for the worked example plus boundary, inconsistency-detection, and deliberate wrong-result tests.

## Worked Input-to-Output Walkthrough

1. **Unfiltered input:** `["A", "A", "B", "C", "C", "C"]`
   - Grouped counts: `A=2`, `B=1`, `C=3`
   - Summary: `labels=["A", "B", "C"]`, `counts=[2, 1, 3]`, `total=6`
   - Consistency check: labels match counted keys, `2 + 1 + 3 == 6`, and `total == len(rows) == 6` → `consistent=True`.
2. **Filtered input (`["A", "B"]`):**
   - Filtered rows: `["A", "A", "B"]`
   - Summary: `labels=["A", "B"]`, `counts=[2, 1]`, `total=3`
   - Consistency check: `2 + 1 == 3`, and `total == len(filtered_rows) == 3` → `consistent=True`.

## How to Run

From the repository root:

```bash
python3 4-Data-Science-Lifecycle/16-communication/applied-labs/r39-t057/example.py
```

Run the regression and consistency unit tests:

```bash
python3 -m unittest discover -s 4-Data-Science-Lifecycle/16-communication/applied-labs/r39-t057 -p "test_*.py" -v
```

## Expected Output

Running `example.py`:

```text
SIMULATION / MOCK: Worked Chart-Data Consistency Example
Unfiltered rows ['A', 'A', 'B', 'C', 'C', 'C'] -> labels=['A', 'B', 'C'], counts=[2, 1, 3], by_category={'A': 2, 'B': 1, 'C': 3}, total=6, consistent=True
Filtered to ['A', 'B'] -> labels=['A', 'B'], counts=[2, 1], by_category={'A': 2, 'B': 1}, total=3, consistent=True
```

## Scope and Limitations

- **Structural consistency only:** Verifies that labels, counts, and total come from the exact same in-memory list of category strings.
- **Not a full BI or visualization tool:** Does not render charts, clean dirty data, perform multi-table SQL joins, or replace human storytelling judgment (such as avoiding cherry-picking).
