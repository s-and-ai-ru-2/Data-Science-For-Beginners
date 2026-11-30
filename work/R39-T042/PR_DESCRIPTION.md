# [R39-T042] Extend Python/Pandas Lesson with Train-Only Mean Imputation & Boundary Cases

## Summary
- Extended `2-Working-With-Data/07-python/README.md` with a linked section (`Applied Lab: Train-Only Mean Imputation & Boundary Cases (Local Fixture)`) detailing prerequisite tools, exact invocation, fixture cases, expected outputs, and boundary decisions.
- Created `2-Working-With-Data/07-python/applied-labs/r39-t042/example.py` implementing `TrainMeanImputer` (`fit` on training observations only, `transform` using stored `mean_` without refitting): `[2, None, 4]` yields mean `3.0`, transforming `[100, None]` to `[100.0, 3.0]` rather than leaky `[100.0, 100.0]`, and rejecting all-missing/empty training input.
- Explicitly documented and tested the smallest valid (`observed_count == 1`, e.g., `[5]`), boundary (`[None, None]` or `[]` in `transform()`), and invalid (`[]`, `[None]`, `[None, None]` in `fit()`, plus `transform` before `fit`) cases.
- Added `2-Working-With-Data/07-python/applied-labs/r39-t042/test_imputer.py` covering normal, smallest-valid, boundary, invalid, deliberate leaky-result failure, and fresh-process CLI exits.
- Saved fresh-process verification runner and evidence in `work/R39-T042/` (remove `work/R39-T042/` from a later upstream branch).

## Lesson Alignment & Where Simplifications Stop
- **How it illustrates the lesson:** `2-Working-With-Data/07-python/README.md` introduces missing values (`NaN`) and `.mean()`. Separating `fit(train)` from `transform(validation)` prevents validation data from leaking into training summary statistics.
- **Where simplifications stop:** Runs in pure Python standard library on 1D in-memory lists rather than multi-column Pandas DataFrames, COVID/CORD-19 CSV files, or full ML training pipelines.

## Checks & Evidence
- Test suite: `python3 -m unittest discover -s 2-Working-With-Data/07-python/applied-labs/r39-t042 -p "test_*.py"` (`Ran 7 tests`, exit `0`).
- Verification runner: `python3 work/R39-T042/run_checks.py` (7/7 checks passed in fresh subprocesses, exit `0`, including non-zero exit verification on all-missing training input, leaky `[100, 100]` assertion, and failing `unittest` assertion).
- Evidence file: `work/R39-T042/results.json`
