# Histogram Boundary Accounting Experiment (`R39-T058`)

> **SIMULATION / MOCK:** This local experiment uses small, synthetic Python lists to check histogram bin-edge rules and operation counts. It makes no claim about real-world model accuracy, hardware speed, or cloud service behavior.

## What This Example Shows

The lesson introduces intervals `[t1, t2)` and histograms that group data values into bins. This script implements explicit boundary accounting for ordered bin edges:

- Every non-final bin is **half-open** `[a, b)` (includes `a`, excludes `b`).
- The **final bin** is **right-inclusive** `[a, b]` (includes both `a` and `b`).
- Values below the first edge or above the last edge are reported separately instead of being silently dropped or forced into an end bin.
- Every run checks the accounting invariant: `sum(counts) + outside_count == total_values`.

## Exact Run Commands (Python Standard Library Only)

Run the worked example and three-configuration comparison:

```bash
python3 1-Introduction/04-stats-and-probability/applied-labs/r39-t058/example.py
```

Run the unit tests:

```bash
python3 -m unittest discover -s 1-Introduction/04-stats-and-probability/applied-labs/r39-t058 -p "test_*.py" -v
```

## Exact Fixture and Expected Output

- **Edges:** `[0, 10, 20]` (two bins: `[0, 10)` and `[10, 20]`)
- **Values:** `[0, 9, 10, 20]`
- **Expected counts:** `[2, 2]` (`0` and `9` fall in `[0, 10)`; `10` and `20` fall in `[10, 20]`)
- **Outside values:** `below = []`, `above = []` (`outside_count = 0`)

With outside values `[-1, 0, 9, 10, 20, 21]` and edges `[0, 10, 20]`:

- **Expected counts:** `[2, 2]`
- **Below range:** `[-1]`
- **Above range:** `[21]`

## Three-Configuration Comparison

Using the fixed sample `[0, 3, 9, 10, 14, 20, -2, 25]` and measuring exact correctness plus deterministic boundary comparisons:

| Configuration | Bins | Expected Counts | Outside | Comparisons | Correct |
|---|---:|---|---:|---:|:---:|
| Coarse (`[0, 10, 20]`) | 2 | `[3, 3]` | 2 | 21 | Yes |
| Medium (`[0, 5, 10, 15, 20]`) | 4 | `[2, 1, 2, 1]` | 2 | 28 | Yes |
| Fine (`[0, 2, 4, ..., 20]`) | 10 | `[1, 1, 0, 0, 1, 1, 0, 1, 0, 1]` | 2 | 46 | Yes |

**Observed trade-off:** More bins give finer detail across `[0, 20]`, while a linear scan of bin edges uses more comparisons per in-range value. All three layouts satisfy exact boundary accounting, and this local check says nothing about real-world model accuracy.
