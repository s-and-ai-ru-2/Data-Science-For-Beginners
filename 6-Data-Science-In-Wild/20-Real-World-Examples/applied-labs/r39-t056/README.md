# Applied Lab R39-T056: Security-Scenario Structural Rubric (SIMULATION / MOCK)

This folder holds a small, standard-library-only Python teaching example for Lesson 20 ([Data Science in the Real World](../../README.md)).

> **SIMULATION / MOCK:** All scenarios, threat names, and control labels are fictional local fixtures. No real cloud service, hardware device, network call, or trained model is used.

## Files

- [example.py](./example.py) — defines `THREAT_CONTROLS`, three fictional `SCENARIOS`, the single-function baseline `check_baseline()`, the extracted helper `has_missing_fields()`, and the refactored `check_scenario()`.
- [test_example.py](./test_example.py) — unit tests verifying `"pass"`, `"fail"`, and `"review"` outcomes, before/after equivalence, boundary cases, and deliberate wrong-expectation failure detection.

## How to Run

From the repository root:

```bash
python3 6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t056/example.py
```

Run the unit tests:

```bash
python3 -m unittest discover -s 6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t056 -p "test_*.py"
```

## Expected Output

Running `example.py`:

```text
SIMULATION / MOCK: Security-Scenario Structural Rubric Checker
- banking_fraud_pii_access (Data Science + Industry): baseline=pass, refactored=pass
- research_dataset_missing_asset (Data Science + Research): baseline=fail, refactored=fail
- sustainability_api_mismatched_control (Data Science + Sustainability): baseline=review, refactored=review
```

## Scope and Limitations

- **Structural checks only:** The script checks that `asset`, `threat`, `control`, and `residual_risk` are non-empty and that `control` appears in the mock `THREAT_CONTROLS` lookup table for `threat`.
- **Human review required:** Automated grading cannot judge whether a `residual_risk` explanation is technically accurate or sufficient for a real production system.
