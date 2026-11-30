# R39-T055 — Security-Scenario Rubric: Offline Service Adapter

**Lesson:** [Introduction to the Data Science Lifecycle](../../README.md)
**Task type:** Offline service adapter
**Author:** Akul Agarwal (2601010023)

## Overview

This applied lab extends the Data Science Lifecycle lesson with a
**security-scenario rubric checker** that uses an offline service adapter
pattern.

The external dependency (a threat-intelligence API) is put behind a
callable interface (`RiskAssessor`) and a deterministic local adapter
(`LocalRiskAssessor`) is supplied for testing.

## What the Mock Does NOT Establish

| Real-service behavior | Mock limitation |
|---|---|
| Live threat-intelligence feed | Static keyword matching only |
| Network latency / timeouts | Instant local execution |
| Authentication / authorization | No auth required |
| Rate limiting / quotas | No limits |

## Documented Fixture

| Scenario | Expected Result |
|---|---|
| Complete (all fields, related control) | **PASS** |
| Missing asset | **FAIL** — issue on missing field |
| Unrelated control | **PASS with FLAG** — flagged for human review |

## Scope and Limitations

- **No actual lifecycle pipeline** is orchestrated.
- **Keyword-overlap heuristic** is a simplification; real reviews need
  domain experts.
- **No cloud service or GPU** required.

## Invocation

```bash
python3 example.py
python3 -m unittest discover -s . -p "test_*.py" -v
```

## Expected Output

```
$ python3 example.py
[PASS] Complete scenario
[FAIL] Missing-asset scenario
  ISSUE: Missing or empty required field: 'asset'
[PASS] Unrelated-control scenario
  FLAG:  Control appears unrelated to the stated threat — flagged for human review

--- Mock limitations ---
The LocalRiskAssessor does NOT establish:
  - Real threat-intelligence feed currency
  - Network latency / timeout behavior
  - Authentication / authorization flows
  - Rate limiting or quota enforcement
```

## Prerequisites

- Python 3.8+ (standard library only)
- Local checkout of this repository
