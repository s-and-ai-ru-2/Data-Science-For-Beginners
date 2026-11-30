# [R39-T041] Extend Statistics & Probability Lesson with Explicit Half-Open Bin Counting

## Summary
- Extended `1-Introduction/04-stats-and-probability/README.md` with a linked section (`Applied Lab: Explicit Half-Open Bin Counting (Local Simulation)`) connecting public inputs/outputs (`values`, `bins`, `intervals`, `counts`, `in_range_count`, `outside_range`, `total_count`) to the lesson concepts (`P(t_1 <= X < t_2)`, histogram bins, sample size `n`, and out-of-range observations).
- Created `1-Introduction/04-stats-and-probability/applied-labs/r39-t041/example.py` implementing `count_in_bins`: bins `[0, 10, 20]` with values `[0, 9, 10, 20]` yield `counts = [2, 2]` and `outside_range = []`.
- Added `1-Introduction/04-stats-and-probability/applied-labs/r39-t041/test_bins.py` covering normal, boundary, failure, concept-mapping, deliberate-wrong-result, and fresh-process CLI tests.
- Saved fresh-process verification runner and evidence in `work/R39-T041/` (remove `work/R39-T041/` from a later upstream branch).

## Lesson Alignment & Where Simplifications Stop
- **How it illustrates the lesson:** Connects half-open interval probability notation `P(t_1 <= X < t_2)` and histogram bin frequencies from `1-Introduction/04-stats-and-probability/README.md` to deterministic bin counting with explicit out-of-range reporting.
- **Where simplifications stop:** Runs locally in pure Python standard library on small in-memory fixtures rather than loading the SOCR MLB dataset, rendering Matplotlib histograms/box plots, computing PDFs, or running `scipy.stats.ttest_ind`.

## Checks & Evidence
- Test suite: `python3 -m unittest discover -s 1-Introduction/04-stats-and-probability/applied-labs/r39-t041 -p "test_*.py"` (`Ran 7 tests`, exit `0`).
- Verification runner: `python3 work/R39-T041/run_checks.py` (9/9 checks passed in fresh subprocesses, exit `0`, including non-zero exit verification on invalid bins/values, wrong `--expected-counts 3,1`, and failing `unittest` assertion).
- Evidence file: `work/R39-T041/results.json`
