# Applied example R39-T047: client-consent gate (worked example with checks)

This lab is a small, local state machine. It models a server request that asks
a client to sample a model. The client that owns the request approves it or
denies it. The model is a **SIMULATED** stub called `FakeModel`.

## How this relates to the lesson (and where it does not)

The [Analyzing lesson](../../README.md) is about Exploratory Data Analysis
(EDA): `describe()`, `sample()`, `query()`, visualisations and `isna()`.
**The lesson does not cover consent, client ownership or request states.**
This lab is an extension, not a summary of the lesson.

**"Sampling" here means asking a model for output. It is not pandas
`DataFrame.sample()`**, which picks random rows from a dataset.

The link to the lesson is narrow. The lesson says analyzing "can also focus on
confirming a model is correctly addressing these questions". Before you trust
model output, you check that the model ran only when it was allowed to. The
worked example produces a small log (one row per event). You check that log
the way the lesson checks data: count stub calls per state, and treat a
duplicate decision as an inconsistency that must be rejected.

The example covers three ideas:

- **Consent state:** each request is `PENDING`, `APPROVED`, `DENIED` or
  `COMPLETED`.
- **Client ownership:** only the client that owns the request can decide.
- **Duplicate decisions:** a request can be decided only once.

## The three consent rules

1. A denied request never calls the model stub.
2. An approved request calls the model stub exactly once.
3. A completed request cannot be approved again. A denied request cannot be
   decided again either.

A decision by a different `client_id` raises `NotOwner` and changes nothing.
A second decision raises `InvalidTransition` and does not call the stub.
An empty `request_id` or `client_id` raises `ValueError`.

## State diagram

```mermaid
stateDiagram-v2
    [*] --> PENDING: create(request_id, client_id, prompt)
    PENDING --> APPROVED: approve(owner)
    APPROVED --> COMPLETED: stub called once, result stored
    PENDING --> DENIED: deny(owner), stub never called
    COMPLETED --> [*]
    DENIED --> [*]
```

Text version:

```text
PENDING --approve(owner)--> APPROVED --stub runs once--> COMPLETED
PENDING --deny(owner)-----> DENIED
COMPLETED / DENIED: any approve() or deny() -> InvalidTransition (no stub call)
any state: decision by non-owner -> NotOwner (no change, no stub call)
```

`APPROVED` lasts only while the stub runs. After `approve()` returns, the
state is `COMPLETED`. The checks look at the owner first, then the state.

## Worked example: input to output

Input (fixed, in `run_worked_example()` in `example.py`):

- Request `req-A`, owner `client-1`, prompt `summarise word counts`, own
  `FakeModel`. Steps: create, approve by `client-1`, approve again by
  `client-1`.
- Request `req-B`, owner `client-2`, same prompt, own `FakeModel`. Steps:
  create, approve by `client-9` (not the owner), deny by `client-2`, approve
  by `client-2`.

Output: one row per step. `stub_calls` is that request's `FakeModel.call_count`
after the step.

| step | event | state | stub_calls |
|---:|---|---|---:|
| 1 | create req-A for client-1 | PENDING | 0 |
| 2 | approve req-A by client-1 | COMPLETED | 1 |
| 3 | approve req-A by client-1 (rejected: InvalidTransition) | COMPLETED | 1 |
| 4 | create req-B for client-2 | PENDING | 0 |
| 5 | approve req-B by client-9 (rejected: NotOwner) | PENDING | 0 |
| 6 | deny req-B by client-2 | DENIED | 0 |
| 7 | approve req-B by client-2 (rejected: InvalidTransition) | DENIED | 0 |

How to read it:

- Step 2: approval calls the stub once and the request ends `COMPLETED`. The
  stored result is `SIMULATED reply: 3 example rows`.
- Step 3: the second approval is rejected and the count stays at 1.
- Step 5: the wrong client is rejected and the request stays `PENDING`.
- Steps 6 and 7: denial never calls the stub, and later approval is rejected.

This table is a regression test. `EXPECTED_WORKED_EXAMPLE` in
`test_example.py` holds the same rows. One test compares
`run_worked_example()` with it. Another test checks that this README contains
exactly this table.

## Prerequisites

- Python 3 (standard library only). No `pip install` is needed.
- A local checkout of this repository.

## Run it

From the repository root:

```bash
python3 4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t047/example.py
```

Expected output:

```text
Client-consent gate worked example (FakeModel is SIMULATED)

| step | event | state | stub_calls |
|---:|---|---|---:|
| 1 | create req-A for client-1 | PENDING | 0 |
| 2 | approve req-A by client-1 | COMPLETED | 1 |
| 3 | approve req-A by client-1 (rejected: InvalidTransition) | COMPLETED | 1 |
| 4 | create req-B for client-2 | PENDING | 0 |
| 5 | approve req-B by client-9 (rejected: NotOwner) | PENDING | 0 |
| 6 | deny req-B by client-2 | DENIED | 0 |
| 7 | approve req-B by client-2 (rejected: InvalidTransition) | DENIED | 0 |
```

Run the checks (normal, boundary, failure and regression cases):

```bash
python3 -m unittest discover -s 4-Data-Science-Lifecycle/15-analyzing/applied-labs/r39-t047 -p "test_*.py"
```

Expected result: `Ran 14 tests` and `OK`, with exit code 0. If any assertion
fails, unittest exits with a non-zero code.

## Scope and limitations

- `FakeModel` is **SIMULATED**. It returns a fixed string and counts calls.
  There is no real model.
- No client device, no server, no network and no real protocol. Everything
  runs in one Python process.
- No concurrency, persistence, timeouts or authentication. `client_id` is a
  plain string, not a verified identity.
- This lab makes no claims about real hardware, cloud services or model
  performance.
- Any extension to a real service (a real model, client or provider) needs
  separate credentials or hardware and is out of scope.
