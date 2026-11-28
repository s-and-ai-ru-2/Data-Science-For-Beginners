# Category summary: labels, counts and total (R39-T046)

Before a bar chart can be trusted, its labels, bar heights and displayed total
must come from the same data. This example checks that on six rows.

## How it maps to the lesson

The lesson section [Explore bar charts](../../README.md#explore-bar-charts)
counts birds per category with pandas. This example does the same steps in
plain Python:

- **Grouping:** `count_categories(rows, include)` counts rows per label.
- **Alignment:** `counts[i]` belongs to `labels[i]`; labels are sorted.
- **Aggregate total:** `total` is the sum of the counts that are shown, so it
  changes when the rows are filtered.

`summarize_baseline()` is the straightforward first version. `summarize()` is
the refactor: it moves counting into `count_categories()` and keeps the same
contract. The tests compare both on the fixture, the filtered fixture and the
boundary cases.

| Function | Returns |
|---|---|
| `summarize(rows, include=None)` | `labels`, `counts`, `total` |
| `check_consistency(summary)` | `True` if lengths and sum agree |

A label that is not a string, or an `include` that is a single string instead of
a collection, raises `ValueError`.

## Prerequisites

Python 3 (standard library only) and a local checkout of this repository.

## Run it

From the repository root:

```bash
python3 3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t046/example.py
```

Fixture: rows `A, A, B, C, C, C`; the filtered run keeps `A` and `B`.

Output:

```text
All rows: {'labels': ['A', 'B', 'C'], 'counts': [2, 1, 3], 'total': 6}
A and B only: {'labels': ['A', 'B'], 'counts': [2, 1], 'total': 3}
```

Run the tests, also from the repository root:

```bash
python3 -m unittest discover -s 3-Data-Visualization/09-visualization-quantities/applied-labs/r39-t046 -p "test_*.py"
```

## Where the simplification stops

- No plotting and no real dataset. The six rows are made up.
- `check_consistency()` only compares lengths and the sum. It **cannot detect
  counts swapped between labels**: `[1, 2, 3]` for `A, B, C` still passes,
  although the correct counts are `[2, 1, 3]`. The tests catch a swap only for
  the inputs whose expected counts they list.
- It makes no claims about hardware, cloud services or model performance. Any
  extension that uses a real service is out of scope.
