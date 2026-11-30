# [R39-T045] Extend Visualizing Distributions with Explicit Half-Open Bin Counting

## Summary
- Extended `3-Data-Visualization/10-visualization-distributions/README.md` with a linked section (`Applied Lab: Explicit Half-Open Bin Edges (Mock / Local Adapter)`) detailing prerequisite tools, exact invocation, fixture, expected output, and explicit mock/simulation disclaimers.
- Added `3-Data-Visualization/10-visualization-distributions/applied-labs/r39-t045/example.py` implementing `count_values_in_bins` with explicit half-open bins `[left, right)`, right-inclusive final bin `[left, right]`, and separate reporting of out-of-range values (`below_range`, `above_range`, `outside_range`).
- Placed external data ingestion (`DataFeed`) and histogram/plotting backend (`DistributionBackend`) dependencies behind callable interfaces and supplied deterministic local adapters (`make_local_fixture_feed`, `local_histogram_adapter`).
- Added `3-Data-Visualization/10-visualization-distributions/applied-labs/r39-t045/test_distributions.py` covering normal, boundary, failure, callable-adapter, and deliberate-wrong-result checks.
- Saved fresh-process check runner and verification evidence in `work/R39-T045/` (remove `work/R39-T045/` before merging to a later upstream branch).

## Lesson Alignment & Where Simplifications Stop
- **How it illustrates the lesson:** `3-Data-Visualization/10-visualization-distributions/README.md` uses histograms (`bins=10`, `bins=30`, `bins=40`) and range filtering (`MaxBodyMass > 1` and `< 60`) to inspect numeric distributions. This lab isolates the core bin-edge inclusion rule—bins `[0, 10, 20]` partition `[0, 10)` and `[10, 20]` so `[0, 9, 10, 20]` yields counts `[2, 2]`—and makes dropped out-of-range values explicit rather than silently omitting them.
- **Where simplifications stop:** This lab operates on small in-memory numeric fixtures in pure Python standard library rather than loading `data/birds.csv` with Pandas, rendering Matplotlib/Seaborn figures, computing 2D histograms, or smoothing distributions via `sns.kdeplot` (`bw_adjust`).

## Real-Service Behaviors NOT Established by the Local Mock
The deterministic local adapters (`make_local_fixture_feed` and `local_histogram_adapter`) do **not** establish:
1. Network transport, authentication, rate limits, timeouts, or partial responses from a remote dataset or analytics service.
2. Real CSV/DataFrame ingestion edge cases from `data/birds.csv` (`NaN`/missing values, malformed rows, type coercion).
3. Matplotlib/Seaborn visual rendering, patch geometry, figure layout, 2D histograms, or KDE bandwidth smoothing.
4. Cloud service scaling, distributed dataset partitioning, or real hardware/GPU performance.

## Checks & Evidence
- Test suite: `python3 -m unittest discover -s 3-Data-Visualization/10-visualization-distributions/applied-labs/r39-t045 -p "test_*.py"` (`Ran 14 tests`, exit `0`).
- Verification runner: `python3 work/R39-T045/run_checks.py` (9/9 checks passed in fresh subprocesses, exit `0`, including deliberate non-zero exit verification on wrong expected counts and failing `unittest` assertion).
- Evidence file: [work/R39-T045/results.json](results.json)
