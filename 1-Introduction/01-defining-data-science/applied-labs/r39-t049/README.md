# Applied example R39-T049: security-scenario rubric checker

This is a small, local, toy example for the
[Defining Data Science](../../README.md) lesson. It shows how a structural
rubric checker for scenario answers works, and it compares three ways of
matching a control to a threat on a small set of hand-labelled cases.

> **Scope.** Every scenario and labelled case is FICTIONAL. This is not a real
> security assessment. It makes no claims about real-world accuracy,
> hardware, cloud services or model performance. No ML model is used.

## How it maps to the lesson

The lesson has no section on security, threats or grading. So each scenario
is tied to one of the lesson's data-journey headings instead. Each scenario
protects the kind of data that section describes:

| Scenario (FICTIONAL) | Lesson section | Threat | Control |
| --- | --- | --- | --- |
| Office IoT temperature feed | Where to get Data | tampering | checksum |
| Stored post-purchase survey table | What you can do with Data | data leak | access control |
| Online course quiz scores | Digitalization and Digital Transformation | loss | backup |

Each scenario is a dict with the keys `name`, `lesson_section`, `asset`,
`threat`, `control` and `residual_risk`. A test checks that every
`lesson_section` is a heading that really exists in the lesson README.

## The rubric

`check_scenario(scenario, config="normalized")` returns a status and a list
of reasons:

- **FAIL**: `asset`, `threat`, `control` or `residual_risk` is missing or
  blank. A scenario without an asset always fails.
- **FLAG** (needs human review): the threat is not in the table, or the
  control is not an allowed control for the threat. Allowed controls come
  from a small explicit table:

  | Threat | Allowed controls |
  | --- | --- |
  | data leak | encryption, access control |
  | tampering | checksum, signing |
  | loss | backup |

- **PASS**: otherwise, with no reasons.

Extra keys are ignored. Non-dict input raises `TypeError`, and an unknown
config raises `ValueError`.

`RUBRIC_DEMO` shows all three verdicts on data you can see. It keeps one
complete scenario (PASS) and derives two variants from the scenarios: the
survey scenario with its asset removed (FAIL), and the IoT scenario with
its control changed to `backup`, which does not address `tampering` (FLAG).
`python3 example.py` prints these as a "Rubric demo" block.

**Humans judge the explanations. The checker only checks structure.** Two
answers with the same fields but very different explanation text get the same
verdict, and a test checks this.

## Limits of automated grading

- A PASS means the answer is complete and consistent with the table. It does
  not mean the answer is good, realistic or safe.
- The checker cannot judge whether the residual risk is honest or whether the
  asset is described well.
- The threat table is tiny and was written by hand. Real threats and controls
  are many more, and they often overlap.
- Word matching is brittle. The experiment below shows how much the matching
  rule alone changes the verdicts.

## The experiment

The experiment compares three configurations for matching a control to a
threat:

- `strict`: exact, case-sensitive match against the table.
- `normalized`: trim and lowercase, then map through a small synonym list
  (for example `tls encryption` to `encryption`, `hash check` to `checksum`).
- `lenient`: the control passes if an allowed control name appears anywhere
  in its text.

`run_experiment()` runs each configuration over 12 FICTIONAL labelled cases.
These cases include harmless wording variants (`Access Control`,
`TLS encryption`, `Hash check`, `SHA-256 checksum`) and negated controls
(`no backup`, `without encryption`).

**Metric:** correct verdicts out of the total, plus two error counts. A
**false flag** means the case was expected to PASS but was flagged. A
**missed flag** means the case was expected to be FLAGged but passed.

| config | correct/total | false flags | missed flags |
| --- | --- | --- | --- |
| strict | 8/12 | 4 | 0 |
| normalized | 11/12 | 1 | 0 |
| lenient | 9/12 | 1 | 2 |

**Trade-off:** `strict` never misses a flag, but it wrongly flags 4 harmless
wordings. `lenient` accepts most wordings, but it misses 2 negated controls,
because "no backup" contains "backup". `normalized` scores best here only
because its synonym list was written for these cases. It still flags
`SHA-256 checksum`, a wording it was never taught. These numbers describe
12 toy cases. They are not a measure of real-world accuracy.

## How to run

Prerequisites: Python 3 (standard library only) and a local checkout of this
repository. No network, downloads or credentials are needed.

From the repository root:

```bash
python3 1-Introduction/01-defining-data-science/applied-labs/r39-t049/example.py
```

Expected output:

```text
Scenarios (FICTIONAL), config 'normalized':
- FICTIONAL: Office IoT temperature feed
  lesson section: Where to get Data
  verdict: PASS (reasons: none)
- FICTIONAL: Stored post-purchase survey table
  lesson section: What you can do with Data
  verdict: PASS (reasons: none)
- FICTIONAL: Online course quiz scores
  lesson section: Digitalization and Digital Transformation
  verdict: PASS (reasons: none)

Rubric demo (derived from the scenarios above):
- complete scenario: FICTIONAL: Office IoT temperature feed
  verdict: PASS (reasons: none)
- asset removed: FICTIONAL: Stored post-purchase survey table
  verdict: FAIL (reasons: missing or blank field: asset)
- mismatched control (tampering + backup): FICTIONAL: Office IoT temperature feed
  verdict: FLAG (reasons: control 'backup' is not an allowed control for threat 'tampering' (config 'normalized'): needs human review)

Experiment over 12 FICTIONAL labelled cases:
| config | correct/total | false flags | missed flags |
| --- | --- | --- | --- |
| strict | 8/12 | 4 | 0 |
| normalized | 11/12 | 1 | 0 |
| lenient | 9/12 | 1 | 2 |

Trade-off: strict never misses a flag but wrongly flags 4 harmless wordings; lenient accepts most wordings but misses 2 negated controls; normalized scores best on these toy cases only because its synonym list was written for them.
```

Run the tests:

```bash
python3 -m unittest discover -s 1-Introduction/01-defining-data-science/applied-labs/r39-t049 -p "test_*.py"
```
