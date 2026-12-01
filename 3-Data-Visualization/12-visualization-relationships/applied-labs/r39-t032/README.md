# Applied Lab R39-T032: Category Summary & Label/Total Alignment

## Lesson Connection

This minimal local example extends [Visualizing Relationships: All About Honey](../../README.md) by isolating three core concepts behind grouped visualizations (`relplot`, `lineplot`, `FacetGrid`):

- **Grouping by category**: Aggregates discrete category labels (`A`, `B`, `C`) into per-group counts, mirroring how Lesson 12 groups honey observations by `state` or `year`.
- **Label/value alignment**: Binds `labels` and `counts` into a single aligned `CategorySummary` and verifies `len(labels) == len(counts)` with unique labels, preventing mismatched legends or axes.
- **Aggregate total consistency**: Ensures the displayed `total` always equals `sum(counts)` for the exact filtered slice (`A,A,B,C,C,C` -> `total=6`; filtered to `A,B` -> `total=3`).

## Boundary Decision (Valid, Boundary, Invalid)

- **Smallest valid case**: One non-empty category label (`["A"]` -> `A=1,total=1`).
- **Boundary case (`total=0`)**: Empty input `[]` or a valid filter matching zero rows (`--filter Z` or `--filter ""`) returns `labels=(), counts=(), total=0` (`total=0`) rather than failing, so empty chart slices still obey `sum(counts) == total`. Duplicate filter entries (`("A", "A")`) are deduplicated so counts are never inflated.
- **Invalid cases**: Blank/whitespace labels (`""`, `"   "`) raise `ValueError`, non-string values (`None`) raise `TypeError`, and mismatched `(labels, counts, total)` raise `ValueError` in `verify_summary_alignment`.

## Scope & Simulation / Mock Labeling

- **Simulated data**: Uses synthetic in-memory category sequences (`A,A,B,C,C,C`) as a local stand-in for grouped rows from `honey.csv`.
- **Where simplifications stop**: Does not read `honey.csv`, render Seaborn/Matplotlib figures, or make claims about real agricultural trends, hardware, or cloud services.

## Prerequisites

- Python 3 standard library (`argparse`, `collections`, `dataclasses`, `unittest`)
- Local checkout of this repository

## Fixture & Exact Invocation

Run full summary (`A,A,B,C,C,C`):

```bash
python3 3-Data-Visualization/12-visualization-relationships/applied-labs/r39-t032/example.py
```

Expected output:

```text
A=2,B=1,C=3,total=6
```

Run filtered summary (`A,B`):

```bash
python3 3-Data-Visualization/12-visualization-relationships/applied-labs/r39-t032/example.py --filter A,B
```

Expected output:

```text
A=2,B=1,total=3
```

Run the automated checks:

```bash
python3 -m unittest discover -s 3-Data-Visualization/12-visualization-relationships/applied-labs/r39-t032 -p "test_*.py"
```
