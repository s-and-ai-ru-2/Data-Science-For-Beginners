# Applied example (R39-T050): security-scenario rubric

This local example adds a small scenario assessment to the lesson
[Data Science in the Cloud: The "Low code/No code" way](../../README.md).
It encodes three **FICTIONAL** security scenarios as structured answers and
checks them with a rubric checker written in plain Python.

> **Scope:** No Azure or other cloud service is used. Nothing is uploaded,
> deployed or called over the network. Cloud behaviour is only **SIMULATED**
> (described in text). This is not a real security assessment. It makes no
> claim about hardware, cloud service behaviour or model performance.

## How it maps to the lesson

The lesson uses Azure ML Studio to upload a dataset, train a model with
AutoML, deploy it and call the endpoint, all with little or no code. Each of
those steps creates something worth protecting. The example picks three of
those steps and asks: what is the asset, what could go wrong, which control
addresses it, and what risk is left?

| Scenario (FICTIONAL) | Lesson section | Asset | Threat | Control |
| --- | --- | --- | --- | --- |
| Patient CSV uploaded to the workspace | `2.3 Loading the Dataset` | heart-failure patient records | data exposure | access control |
| Model endpoint deployed by an invented clinic | `3.1 Model deployment` | deployed prediction endpoint | unauthenticated access | enable authentication |
| `api_key` pasted into a shared consume script | `3.2 Endpoint consumption` | endpoint primary key | credential leak | secret store |

Each scenario also has a `residual_risk` field, for example "a holder of a
valid key can still send requests".

**Where the simplification stops:** in the lesson the real platform does the
work. Here the scenarios are short text records, and the "allowed controls"
table is a small fixed list chosen for teaching. It is not a complete
security catalogue.

## The rubric

Each scenario is a dict with the fields `name`, `lesson_section`, `asset`,
`threat`, `control` and `residual_risk`. `check_scenario(scenario)` returns
`(status, reasons)`:

- **FAIL**: a required field is missing or blank (for example, no asset).
- **FLAG**: the threat is not in `THREAT_CONTROLS`, or the control is not
  allowed for that threat. A human must review it.
- **PASS**: all fields are filled and the control is allowed for the threat.

The threat to allowed-controls table:

| Threat | Allowed controls |
| --- | --- |
| data exposure | access control, encryption at rest, data minimisation |
| unauthenticated access | enable authentication, network restriction |
| credential leak | secret store, key rotation |

Values are compared after `strip()` and `lower()`. A whitespace-only value
counts as blank. Extra keys are ignored. Input that is not a dict raises
`TypeError`.

### Humans judge explanations; the checker checks structure

The checker only checks the structural rubric above. It does not read the
explanation for quality. A weak or wrong `residual_risk` sentence gets the
same verdict as a good one if the structure is the same (a test proves
this). A FLAG does not mean "wrong". It means "the table cannot decide, ask
a person".

### Limits of automated grading

- A control that is valid in real life but missing from the table is
  FLAGged, not rejected.
- An allowed control can still be a poor fit for the specific asset. The
  checker cannot see that.
- The checker cannot tell whether the residual risk is realistic, complete
  or honest.
- Matching is by exact phrase (after normalising), so synonyms such as
  "auth on" are FLAGged.

## Applied questions

Each question has an expected answer, a rationale and a check function that
computes the real answer by running the code.

1. **Q1 (predict).** What status does `check_scenario` return for the
   `3.1 Model deployment` scenario if its control is changed to
   `key rotation`?
   **Answer:** `FLAG`. All fields are filled, so it cannot FAIL.
   `key rotation` is allowed only for `credential leak`, not
   `unauthenticated access`. Check: `q1_check()` runs the checker.
2. **Q2 (diagnose).** The `3.2 Endpoint consumption` scenario with `asset`
   set to three spaces returns FAIL. Which field causes it?
   **Answer:** `asset`. `normalise()` turns `'   '` into `''`, which counts
   as blank. Check: `q2_check()` runs the checker and reads the field named
   in the single FAIL reason.
3. **Q3 (boundary).** What is returned for (a) a whitespace-only control,
   (b) threat `'  Data Exposure '` with control `'ACCESS CONTROL'`, and
   (c) the unknown threat `'model theft'`?
   **Answer:** `('FAIL', 'PASS', 'FLAG')`. Chosen policy: blank after
   stripping means missing; case and padding are ignored; an unknown threat
   goes to human review. Check: `q3_check()` runs all three probes.

## Prerequisites

- Python 3 (standard library only)
- A local checkout of this repository

No packages, accounts, credentials, downloads or network access are needed.

## Run it

From the repository root:

```bash
python3 5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t050/example.py
```

Run the tests:

```bash
python3 -m unittest discover -s 5-Data-Science-In-Cloud/18-Low-Code/applied-labs/r39-t050 -p "test_*.py"
```

## Expected output

This is the real output of `example.py`. A test checks that it still
matches.

<!-- expected-output:start -->
```text
R39-T050 security-scenario rubric
All scenarios are FICTIONAL; cloud behaviour is SIMULATED (described only).

Scenarios
1. [PASS] FICTIONAL: patient CSV uploaded to the workspace
   lesson section: 2.3 Loading the Dataset
   asset: heart-failure patient records (CSV dataset)
   threat: data exposure | control: access control
   residual risk: a workspace member with read access can still export the data (SIMULATED, described only)
2. [PASS] FICTIONAL: model endpoint deployed by Riverbend Clinic
   lesson section: 3.1 Model deployment
   asset: deployed heart-failure prediction endpoint
   threat: unauthenticated access | control: enable authentication
   residual risk: a holder of a valid key can still send requests (SIMULATED, described only)
3. [PASS] FICTIONAL: api_key pasted into a shared consume script
   lesson section: 3.2 Endpoint consumption
   asset: endpoint primary key (api_key)
   threat: credential leak | control: secret store
   residual risk: the key is exposed in memory while the script runs (SIMULATED, described only)

Rubric demo
- complete scenario: PASS
- asset removed: FAIL
    reason: missing or blank field: asset
- mismatched control: FLAG
    reason: control 'key rotation' is not listed for threat 'data exposure': needs human review

Applied questions
Q1 (predict): What status does check_scenario return for the '3.1 Model deployment' scenario if its control is changed to 'key rotation'?
   expected: FLAG
   computed: FLAG
   rationale: All fields are filled, so it cannot FAIL. 'key rotation' is allowed only for 'credential leak', not for 'unauthenticated access', so the control does not match the threat and a human must review it.
   check: OK
Q2 (diagnose): The '3.2 Endpoint consumption' scenario with asset set to three spaces returns FAIL. Which field causes it?
   expected: asset
   computed: asset
   rationale: normalise() strips spaces, so '   ' becomes '' and counts as blank. Every other field is filled, so asset is the only reason given.
   check: OK
Q3 (boundary): Policy check: what is returned for (a) a whitespace-only control, (b) threat '  Data Exposure ' with control 'ACCESS CONTROL', (c) unknown threat 'model theft'?
   expected: ('FAIL', 'PASS', 'FLAG')
   computed: ('FAIL', 'PASS', 'FLAG')
   rationale: Chosen policy: values are compared after strip() and lower(). Blank after stripping means missing (FAIL); case and padding are ignored (PASS); a threat not in THREAT_CONTROLS cannot be checked automatically, so it goes to human review (FLAG).
   check: OK
```
<!-- expected-output:end -->
