# R39-T050 expected vs actual

Actual values computed by running `check_scenario` and the Q check functions.

| Case | Expected | Actual |
| --- | --- | --- |
| Normal: complete scenario | PASS, [] | ('PASS', []) |
| Normal: all 3 SCENARIOS | PASS x3 | ['PASS', 'PASS', 'PASS'] |
| Failure: asset missing | FAIL, reason mentions asset | ('FAIL', ['missing or blank field: asset']) |
| Failure: blank asset '   ' | FAIL | ('FAIL', ['missing or blank field: asset']) |
| Failure: asset None | FAIL | FAIL |
| Flag: mismatched control 'key rotation' | FLAG, human review | ('FLAG', ["control 'key rotation' is not listed for threat 'data exposure': needs human review"]) |
| Flag: unknown threat 'model theft' | FLAG, human review | ('FLAG', ["unknown threat 'model theft': needs human review"]) |
| Boundary: extra keys | PASS | PASS |
| Boundary: non-dict (None, str, list, int) | TypeError x4 | ['TypeError', 'TypeError', 'TypeError', 'TypeError'] |
| Boundary: '  Data Exposure ' / 'ACCESS CONTROL' | PASS | PASS |
| Boundary: whitespace-only control | FAIL (control) | ('FAIL', ['missing or blank field: control']) |
| Structure-only: reworded text | same as original | ['PASS', 'PASS', 'PASS'] |
| Rubric demo order | PASS, FAIL, FLAG | ['PASS', 'FAIL', 'FLAG'] |
| Q1 (predict) | 'FLAG' | 'FLAG' |
| Q2 (diagnose) | 'asset' | 'asset' |
| Q3 (boundary) | ('FAIL', 'PASS', 'FLAG') | ('FAIL', 'PASS', 'FLAG') |

## Other checks

| Check | Expected | Actual |
| --- | --- | --- |
| Lesson link: lesson_section headings exist | found | found |
| Regression: lab README output == example.py output | equal | equal (test OK) |
| Full unittest run | nonzero count, exit 0 | Ran 28 tests, exit code: 0 |
| Negative check (Q1 FLAG -> PASS in temp copy) | unittest exit != 0 | unittest exit code: 1 |
