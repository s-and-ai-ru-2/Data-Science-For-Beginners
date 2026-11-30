# R39-T051 — Security-Scenario Rubric: Boundary-Case Lesson Extension

**Lesson:** [Data Science in the Cloud: The Azure ML SDK Way](../../README.md)
**Task type:** Boundary-case lesson extension
**Author:** Akul Agarwal (2601010023)

## Overview

This applied lab extends the Azure ML SDK lesson with a **security-scenario
rubric checker**.  Three fictional scenarios are encoded with four fields
(`asset`, `threat`, `control`, `residual_risk`) and validated against a
structural rubric:

| Scenario | Expected Result |
|---|---|
| Complete (all fields present, control keyword-related to threat) | **PASS** |
| Missing asset (empty `asset` field) | **FAIL** — error on missing field |
| Unrelated control (control shares no keywords with threat) | **PASS with FLAG** — flagged for human review |

## Scope and Limitations

- **No Azure subscription** is required.  All scenarios use local string
  fixtures — no cloud resource is accessed.
- **Keyword-overlap heuristic** is a simplification; a real security review
  would need domain-expert judgement to determine threat-control relevance.
- **Residual-risk** is free-text; a production risk register would quantify
  likelihood × impact.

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
[PASS] Complete scenario
[FAIL] Missing-asset scenario
  ERROR: Missing or empty required field: 'asset'
[PASS] Unrelated-control scenario
  FLAG:  Control appears unrelated to the stated threat — flagged for human review
```

## Prerequisites

- Python 3.8+ (standard library only)
- Local checkout of this repository
