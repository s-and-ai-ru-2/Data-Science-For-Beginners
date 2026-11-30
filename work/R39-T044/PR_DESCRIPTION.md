# [R39-T044] Extend Low-Code Cloud Lesson with Structural Risk Rubric & State Invariants

## Summary
- Extended `5-Data-Science-In-Cloud/18-Low-Code/README.md` with a linked section (`Applied Lab: Structural Risk Rubric & State Invariants (Local Simulation)`) documenting prerequisite tools, exact invocation, three fictional scenarios, expected rubric statuses, and explicit simulation/human-review boundaries.
- Created `5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t044/example.py` encoding three fictional scenarios tied to lesson sections (`3.2 Endpoint consumption`, `2.2.2 Creating a compute cluster`, `2.3 Loading the Dataset`) using `asset`, `threat`, `control`, and `residual_risk` fields.
- Recorded intermediate state snapshots across all four evaluation steps (`normalize_and_bind_section`, `check_required_fields`, `check_threat_control_consistency`, `derive_verdict`) and enforced state-to-output invariants (`verify_state_invariants`, `verify_suite_invariants`).
- Added `5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t044/test_rubric.py` verifying normal (`PASS`, `FAIL`, `FLAG_FOR_REVIEW`), boundary, failure, invariant-tampering, and deliberate-wrong-result cases.
- Saved fresh-process verification runner and evidence in `work/R39-T044/` (remove `work/R39-T044/` from a later upstream branch).

## Lesson Alignment & Where Simplifications Stop
- **How it illustrates the lesson:** `5-Data-Science-In-Cloud/18-Low-Code/README.md` highlights operational risks around Azure ML workspaces, low-priority compute clusters, dataset uploads, and ACI endpoint keys/authentication. Encoding each scenario into `asset`, `threat`, `control`, and `residual_risk` makes missing scope (`asset=""`) and mismatched mitigations (compute idle cost control applied to dataset exposure) systematically detectable before human review.
- **Where simplifications stop:** The checker is a deterministic offline structural rubric using local fictional fixtures and keyword-domain rules. It does **not** connect to Azure ML/Key Vault/ACI, train or deploy AutoML models, or replace human review of explanation quality and security adequacy.

## Checks & Evidence
- Test suite: `python3 -m unittest discover -s 5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t044 -p "test_*.py"` (`Ran 9 tests`, exit `0`).
- Verification runner: `python3 work/R39-T044/run_checks.py` (6/6 checks passed in fresh subprocesses, exit `0`, including non-zero exit verification on bad `--expected-statuses` and failing `unittest` assertion).
- Evidence file: `work/R39-T044/results.json`
