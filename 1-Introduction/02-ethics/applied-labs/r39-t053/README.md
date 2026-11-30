# R39-T053 — Group-Metric Comparison: Compare Two Approaches

**Lesson:** [Introduction to Data Ethics](../../README.md)
**Task type:** Compare two approaches
**Author:** Akul Agarwal (2601010023)

## Overview

This applied lab extends the Data Ethics lesson with a **group-metric
comparison** that calculates outcome rates for two fictional groups, reports
sample counts alongside rates, and does **not** infer causation from the
difference.

Two independent implementations are compared with identical inputs:

| Approach | Method |
|---|---|
| `compare_groups` (direct) | Uses the `outcome_rate` helper |
| `independent_calculation` | Uses explicit inline arithmetic |

Both must produce identical results for the documented fixture.

## Documented Fixture

| Group | Outcomes | Rate | n |
|---|---|---|---|
| A | `[1, 0]` | 0.5 | 2 |
| B | `[1, 1, 0, 0]` | 0.5 | 4 |
| Empty | `[]` | **undefined** (raises error) | 0 |

## Scope and Limitations

- **Binary outcomes only** (0 or 1) — real fairness analysis uses continuous metrics.
- **No confidence intervals** — small-n uncertainty is not quantified.
- **No causal inference** — rate differences alone cannot establish causation.

## Invocation

```bash
python3 example.py
python3 -m unittest discover -s . -p "test_*.py" -v
```

## Expected Output

```
$ python3 example.py
=== Direct implementation ===
  Group A: rate=0.5, n=2
  Group B: rate=0.5, n=4
  Rate difference: 0.0
  Note: Rate difference does not imply causation. Sample sizes differ — interpret with caution.

=== Independent calculation (cross-check) ===
  Rate A=0.5, n=2
  Rate B=0.5, n=4
  Rate difference: 0.0

=== Empty group → undefined ===
  Caught: An empty group has an undefined rate (not 0)
```

## Prerequisites

- Python 3.8+ (standard library only)
- Local checkout of this repository
