# Applied Lab R39-T034: Fit/Transform Mean Imputation & State Trace

## Lesson Connection

This minimal local example extends [Working with Data: Python and the Pandas Library](../../README.md) by connecting missing-value handling and summary statistics (`NaN` / `mean()`) to leakage-safe `fit`/`transform` separation:

- **Fit on training only (`fit([2, None, 4])`)**: Computes `train_mean = 3` solely from observed training rows and rejects all-missing (`[None, None]`) or empty training input.
- **Transform validation without refitting (`transform([100, None])`)**: Applies the stored training mean (`3`) to produce `[100, 3]`, avoiding validation leakage (`[100, 100]`).
- **Intermediate state trace & invariant**: Records `init`, `fit`, and `transform_validation` states in `imputer.trace` and checks that `train_mean` never changes during transform and matches every imputed validation slot.

## Scope & Simulation / Mock Labeling

- **Simulated tabular series**: Uses Python standard-library lists (`None`, `float`) as a local stand-in for `pandas.Series` / `DataFrame` missing-value handling.
- **Where simplifications stop**: Uses a single 1D numeric sequence without `pandas`, `numpy`, CSV files, or downstream ML models, and makes no claims about model performance, cloud services, or hardware.

## Prerequisites

- Python 3 standard library (`argparse`, `dataclasses`, `json`, `math`, `unittest`)
- Local checkout of this repository

## Fixture & Exact Invocation

Run the default fixture (`--train 2,None,4 --validation 100,None`):

```bash
python3 2-Working-With-Data/07-python/applied-labs/r39-t034/example.py
```

Expected output summary (`train_mean = 3`, `validation_output = [100, 3]`, 3 recorded trace steps: `init`, `fit`, `transform_validation`).

Run the automated checks:

```bash
python3 -m unittest discover -s 2-Working-With-Data/07-python/applied-labs/r39-t034 -p "test_*.py"
```
