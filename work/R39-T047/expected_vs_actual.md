# R39-T047 expected vs actual

Fixture: `SamplingRequest("req-1", "client-1", "summarise", FakeModel())`.
`FakeModel` is SIMULATED. "Actual" values come from running `example.py` with
Python 3.14.5 on 2026-11-29. Each row matches a test in `test_example.py`, and
all 14 tests pass (see `test_run.txt`).

| # | Test | Case | Expected | Actual | Result |
|---:|---|---|---|---|---|
| 1 | `test_new_request_is_pending` | normal | PENDING, 0 calls, result None | PENDING, 0, None | pass |
| 2 | `test_approve_calls_stub_once_and_completes` | normal | COMPLETED, 1 call, result `SIMULATED reply: 3 example rows` | COMPLETED, 1, `SIMULATED reply: 3 example rows` | pass |
| 3 | `test_deny_never_calls_stub` | normal | DENIED, 0 calls, result None | DENIED, 0, None | pass |
| 4 | `test_second_approve_after_completed_raises` | boundary | InvalidTransition, COMPLETED, 1 call | InvalidTransition, COMPLETED, 1 | pass |
| 5 | `test_approve_after_denied_raises` | boundary | InvalidTransition, DENIED, 0 calls | InvalidTransition, DENIED, 0 | pass |
| 6 | `test_deny_after_completed_raises` | boundary | InvalidTransition, COMPLETED, 1 call | InvalidTransition, COMPLETED, 1 | pass |
| 7 | `test_deny_after_denied_raises` | boundary | InvalidTransition, DENIED, 0 calls | InvalidTransition, DENIED, 0 | pass |
| 8 | `test_wrong_client_approve_changes_nothing` | failure | NotOwner, PENDING, 0 calls, result None | NotOwner, PENDING, 0, None | pass |
| 9 | `test_wrong_client_deny_changes_nothing` | failure | NotOwner, PENDING, 0 calls | NotOwner, PENDING, 0 | pass |
| 10 | `test_owner_can_still_decide_after_wrong_client` | failure | after NotOwner, owner approve gives COMPLETED, 1 call | COMPLETED, 1 | pass |
| 11 | `test_empty_request_id_raises_value_error` | failure | ValueError for `""`, `"   "`, `None` | ValueError for all 3 | pass |
| 12 | `test_empty_client_id_raises_value_error` | failure | ValueError for `""`, `"   "`, `None` | ValueError for all 3 | pass |
| 13 | `test_worked_example_matches_expected_rows` | regression | 7 rows equal to `EXPECTED_WORKED_EXAMPLE` | identical (see `worked_example_output.txt`) | pass |
| 14 | `test_readme_contains_expected_table` | regression | lab README contains `format_table(EXPECTED_WORKED_EXAMPLE)` exactly | found | pass |

## Worked example rows

| step | event | expected state / stub_calls | actual state / stub_calls |
|---:|---|---|---|
| 1 | create req-A for client-1 | PENDING / 0 | PENDING / 0 |
| 2 | approve req-A by client-1 | COMPLETED / 1 | COMPLETED / 1 |
| 3 | approve req-A by client-1 (rejected: InvalidTransition) | COMPLETED / 1 | COMPLETED / 1 |
| 4 | create req-B for client-2 | PENDING / 0 | PENDING / 0 |
| 5 | approve req-B by client-9 (rejected: NotOwner) | PENDING / 0 | PENDING / 0 |
| 6 | deny req-B by client-2 | DENIED / 0 | DENIED / 0 |
| 7 | approve req-B by client-2 (rejected: InvalidTransition) | DENIED / 0 | DENIED / 0 |

## Deliberate wrong result

| Check | Expected | Actual |
|---|---|---|
| Mutated suite (call_count after approve expected as 2) | non-zero exit, 1 failure | exit 1, `FAILED (failures=1)`, `AssertionError: 1 != 2` |
| `negative_check.py` itself | exit 0 (its assertions hold) | exit 0 |
