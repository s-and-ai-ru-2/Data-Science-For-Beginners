# R39-T052 — Histogram Boundary Accounting: Failure and Recovery Example

**Lesson:** [A Brief Introduction to Statistics and Probability](../../README.md)
**Task type:** Failure and recovery example
**Author:** Akul Agarwal (2601010023)

## Overview

This applied lab extends the Statistics and Probability lesson with a
**histogram binning function** that uses half-open bins where the final bin
is right-inclusive.

| Input | Expected Output |
|---|---|
| `bins=[0,10,20]`, `values=[0,9,10,20]` | `counts=[2,2]`, no out-of-range |
| `bins=[0,10,20]`, `values=[-5,0,10,25]` | `counts=[1,1]`, out-of-range=`[-5,25]` |
| `bins=[0,10,20]`, `values=[None,5,None,15]` | `counts=[1,1]`, missing=2 (recovery) |

## Scope and Limitations

- **1-D bins only** — no multivariate histograms.
- **Raw counts** — no density normalization or kernel smoothing.
- **Missing data** is flagged and skipped; subsequent valid values are still
  counted correctly (recovery).

## Invocation

```bash
# Run the demo
python3 example.py

# Run the tests
python3 -m unittest discover -s . -p "test_*.py" -v
```

## Fixture and Expected Output

```
$ python3 example.py
=== Normal case ===
  bins [0,10,20], values [0,9,10,20]
  counts:       [2, 2]
  out_of_range: []

=== Out-of-range values ===
  bins [0,10,20], values [-5,0,10,25]
  counts:       [1, 1]
  out_of_range: [-5, 25]

=== Invalid/missing data then recovery ===
  bins [0,10,20], values [None,5,None,15]
  counts:       [1, 1]
  missing:      2
  errors:       ['Missing value (None) encountered — skipped', 'Missing value (None) encountered — skipped']
  (Recovery: valid values 5 and 15 were still counted)
```

## Prerequisites

- Python 3.8+ (standard library only)
- Local checkout of this repository
