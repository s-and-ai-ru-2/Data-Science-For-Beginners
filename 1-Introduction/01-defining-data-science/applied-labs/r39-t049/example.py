"""Security-scenario rubric checker with a small configuration experiment.

R39-T049 applied example for the "Defining Data Science" lesson.

Everything here is FICTIONAL and runs on toy data only:
- three fictional scenarios, each tied to a heading of the lesson README;
- a structural rubric checker (PASS / FAIL / FLAG);
- an experiment that compares three ways of matching a control to a threat
  on 12 hand-labelled fictional cases.

The checker only verifies structure: are the required fields present, and is
the control one of the allowed controls for the named threat? It never judges
how good the explanation is. A human reviewer does that.

Python 3 standard library only. No network, no randomness, no ML model.
Run with:  python3 example.py
"""

# Fields every answer must contain (non-blank strings).
REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

# Small explicit table: threat type -> controls that address it.
THREAT_CONTROLS = {
    "data leak": {"encryption", "access control"},
    "tampering": {"checksum", "signing"},
    "loss": {"backup"},
}

# Synonyms used only by the "normalized" configuration.
# Keys are already normalized (trimmed, lowercase, single spaces).
CONTROL_SYNONYMS = {
    "tls encryption": "encryption",
    "hash check": "checksum",
    "digital signature": "signing",
    "role-based access": "access control",
    "nightly backup": "backup",
}

# The three configurations compared in the experiment.
CONFIGURATIONS = ("strict", "normalized", "lenient")

# Three FICTIONAL scenarios. lesson_section is an exact heading of the lesson.
SCENARIOS = [
    {
        "name": "FICTIONAL: Office IoT temperature feed",
        "lesson_section": "Where to get Data",
        "asset": "Minute-by-minute temperature readings from office IoT sensors",
        "threat": "tampering",
        "control": "checksum",
        "residual_risk": "A sensor could be faulty before the checksum is "
                         "computed, so wrong readings can still look valid.",
    },
    {
        "name": "FICTIONAL: Stored post-purchase survey table",
        "lesson_section": "What you can do with Data",
        "asset": "Survey answers stored in a relational database table",
        "threat": "data leak",
        "control": "access control",
        "residual_risk": "A person who is allowed to read the table could "
                         "still copy it.",
    },
    {
        "name": "FICTIONAL: Online course quiz scores",
        "lesson_section": "Digitalization and Digital Transformation",
        "asset": "Multiple-choice test results for each course module",
        "threat": "loss",
        "control": "backup",
        "residual_risk": "Results recorded after the last backup can be "
                         "lost.",
    },
]


def _without(scenario: dict, field: str) -> dict:
    """Return a copy of `scenario` with `field` removed."""
    copy = dict(scenario)
    del copy[field]
    return copy


# Rubric demo: one complete scenario and two variants derived from SCENARIOS.
# Each entry is (label, scenario, expected status).
RUBRIC_DEMO = [
    ("complete scenario", SCENARIOS[0], "PASS"),
    ("asset removed", _without(SCENARIOS[1], "asset"), "FAIL"),
    ("mismatched control (tampering + backup)",
     dict(SCENARIOS[0], control="backup"), "FLAG"),
]


def _case(asset, threat, control, residual="Some risk remains."):
    """Build a labelled-case answer dict (helper to keep the list short)."""
    answer = {"threat": threat, "control": control, "residual_risk": residual}
    if asset is not None:
        answer["asset"] = asset
    return answer


# 12 FICTIONAL labelled cases: (case id, answer dict, expected status).
# They include harmless wording variants and negated controls on purpose.
LABELLED_CASES = [
    ("C01 exact checksum", _case("Sensor feed", "tampering", "checksum"),
     "PASS"),
    ("C02 missing asset", _case(None, "loss", "backup"), "FAIL"),
    ("C03 blank asset", _case("   ", "loss", "backup"), "FAIL"),
    ("C04 'Access Control' capitalised",
     _case("Survey table", "data leak", "Access Control"), "PASS"),
    ("C05 'TLS encryption'",
     _case("Survey export", "data leak", "TLS encryption"), "PASS"),
    ("C06 'Hash check'", _case("Sensor feed", "tampering", "Hash check"),
     "PASS"),
    ("C07 'SHA-256 checksum'",
     _case("Sensor feed", "tampering", "SHA-256 checksum"), "PASS"),
    ("C08 'no backup' (negated)", _case("Quiz scores", "loss", "no backup"),
     "FLAG"),
    ("C09 backup for data leak", _case("Survey table", "data leak", "backup"),
     "FLAG"),
    ("C10 missing residual_risk",
     {"asset": "Quiz scores", "threat": "loss", "control": "backup"}, "FAIL"),
    ("C11 'without encryption' (negated)",
     _case("Survey table", "data leak", "without encryption"), "FLAG"),
    ("C12 unknown threat", _case("Web logs", "phishing", "training"), "FLAG"),
]


def normalize_text(text: str) -> str:
    """Trim, lowercase and collapse repeated spaces."""
    return " ".join(text.strip().lower().split())


def control_matches(control: str, threat: str, config: str) -> bool:
    """Return True if `control` counts as an allowed control for `threat`.

    strict:     exact, case-sensitive match against the table.
    normalized: trim/lowercase, then map through CONTROL_SYNONYMS.
    lenient:    an allowed control appears anywhere inside the text.
    """
    allowed = THREAT_CONTROLS[threat]
    if config == "strict":
        return control in allowed
    cleaned = normalize_text(control)
    if config == "normalized":
        return CONTROL_SYNONYMS.get(cleaned, cleaned) in allowed
    if config == "lenient":
        return any(name in cleaned for name in allowed)
    raise ValueError(f"unknown config: {config!r}")


def check_scenario(scenario: dict, config: str = "normalized") -> dict:
    """Check one answer against the structural rubric.

    Returns {"status": "PASS" | "FAIL" | "FLAG", "reasons": [...]}.
    - FAIL: a required field is missing, not a string, or blank.
    - FLAG: unknown threat type, or control not allowed for the threat
      (needs human review).
    - PASS: otherwise (reasons is empty).
    Extra keys (name, lesson_section, ...) are ignored.
    Raises TypeError if `scenario` is not a dict and ValueError for an
    unknown config. The explanation text is never judged.
    """
    if not isinstance(scenario, dict):
        raise TypeError("scenario must be a dict")
    if config not in CONFIGURATIONS:
        raise ValueError(f"unknown config: {config!r}")

    reasons = []
    for field in REQUIRED_FIELDS:
        value = scenario.get(field)
        if not isinstance(value, str) or not value.strip():
            reasons.append(f"missing or blank field: {field}")
    if reasons:
        return {"status": "FAIL", "reasons": reasons}

    threat = normalize_text(scenario["threat"])
    control = scenario["control"]
    if threat not in THREAT_CONTROLS:
        reasons.append(f"unknown threat type '{threat}': "
                       "needs human review")
    elif not control_matches(control, threat, config):
        reasons.append(f"control '{control}' is not an allowed control for "
                       f"threat '{threat}' (config '{config}'): "
                       "needs human review")
    if reasons:
        return {"status": "FLAG", "reasons": reasons}
    return {"status": "PASS", "reasons": []}


def run_experiment() -> list:
    """Run every configuration over LABELLED_CASES and count results.

    false_flags:  expected PASS but the checker said FLAG.
    missed_flags: expected FLAG but the checker said PASS.
    """
    results = []
    for config in CONFIGURATIONS:
        correct = false_flags = missed_flags = 0
        for _case_id, answer, expected in LABELLED_CASES:
            actual = check_scenario(answer, config)["status"]
            if actual == expected:
                correct += 1
            elif expected == "PASS" and actual == "FLAG":
                false_flags += 1
            elif expected == "FLAG" and actual == "PASS":
                missed_flags += 1
        results.append({
            "config": config,
            "correct": correct,
            "total": len(LABELLED_CASES),
            "false_flags": false_flags,
            "missed_flags": missed_flags,
        })
    return results


def format_experiment_table(results: list) -> str:
    """Format experiment results as a Markdown table."""
    lines = [
        "| config | correct/total | false flags | missed flags |",
        "| --- | --- | --- | --- |",
    ]
    for row in results:
        lines.append(f"| {row['config']} | {row['correct']}/{row['total']} "
                     f"| {row['false_flags']} | {row['missed_flags']} |")
    return "\n".join(lines)


TRADE_OFF = ("Trade-off: strict never misses a flag but wrongly flags 4 "
             "harmless wordings; lenient accepts most wordings but misses 2 "
             "negated controls; normalized scores best on these toy cases "
             "only because its synonym list was written for them.")


def _verdict_line(result: dict) -> str:
    """Format a check result as 'verdict: STATUS (reasons: ...)'."""
    reasons = "; ".join(result["reasons"]) or "none"
    return f"verdict: {result['status']} (reasons: {reasons})"


def main() -> None:
    """Print the three scenarios, the rubric demo and the experiment table."""
    print("Scenarios (FICTIONAL), config 'normalized':")
    for scenario in SCENARIOS:
        print(f"- {scenario['name']}")
        print(f"  lesson section: {scenario['lesson_section']}")
        print(f"  {_verdict_line(check_scenario(scenario))}")
    print()
    print("Rubric demo (derived from the scenarios above):")
    for label, scenario, _expected in RUBRIC_DEMO:
        print(f"- {label}: {scenario['name']}")
        print(f"  {_verdict_line(check_scenario(scenario))}")
    print()
    print("Experiment over 12 FICTIONAL labelled cases:")
    print(format_experiment_table(run_experiment()))
    print()
    print(TRADE_OFF)


if __name__ == "__main__":
    main()
