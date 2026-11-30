# [R39-T043] Extend Analyzing Lesson with Client-Side Sampling Consent State Machine

## Summary
- Extended `4-Data-Science-Lifecycle/15-analyzing/README.md` with a linked section (`Applied Lab: Client-Side Sampling Consent State Machine (Mock / Local Simulation)`) documenting prerequisite tools, exact invocation, fixture sequences, expected output, and simulation boundaries.
- Created `4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043/example.py` implementing `ClientSamplingRequest` (`pending` -> `approved` / `denied`), enforcing that denied consent never calls `local_model_stub`, approved consent calls it once, and completed requests reject duplicate decisions (`DuplicateDecisionError`).
- Compared the stateful direct implementation (`run_direct_sequence`) against an explicit expected-result table and stateless independent reference (`EXPECTED_OUTCOME_TABLE` / `independent_reference_eval`) on identical inputs via `compare_direct_vs_reference`.
- Added `4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043/test_consent_state_machine.py` covering normal, boundary, failure, mismatch-detection, and fresh-process CLI exit tests.
- Saved fresh-process verification runner and evidence in `work/R39-T043/` (remove `work/R39-T043/` from a later upstream branch).

## Lesson Alignment & Where Simplifications Stop
- **How it illustrates the lesson:** `4-Data-Science-Lifecycle/15-analyzing/README.md` introduces sampling and data ownership before exploratory analysis (`Sampling and Querying`). Modeling a sampling request as a deterministic state machine ensures client consent governs whether sampling executes and prevents duplicate execution on completed requests.
- **Where simplifications stop:** The lab runs offline in pure Python standard library with a deterministic local stub (`local_model_stub`). It does not implement HTTP/RPC transport, cryptographic consent tokens, concurrent multi-process locking, Pandas `sample()` over the Kaggle email-spam CSV, or real trained-model inference.

## Checks & Evidence
- Test suite: `python3 -m unittest discover -s 4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t043 -p "test_*.py"` (`Ran 8 tests`, exit `0`).
- Verification runner: `python3 work/R39-T043/run_checks.py` (7/7 checks passed in fresh subprocesses, exit `0`, including non-zero exit verification on invalid decision, wrong `--expected-calls`, and failing `unittest` assertion).
- Evidence file: `work/R39-T043/results.json`
