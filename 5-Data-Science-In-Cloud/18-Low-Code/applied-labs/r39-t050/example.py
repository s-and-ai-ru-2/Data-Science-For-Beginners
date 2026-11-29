"""R39-T050: security-scenario rubric checker for the low-code ML lesson.

Everything here is FICTIONAL and local. The three scenarios describe
steps from the lesson "Data Science in the Cloud: The 'Low code/No code'
way" (uploading a dataset, deploying a model, consuming an endpoint), but
no Azure or other cloud service is called. Cloud behaviour is only
described in text (SIMULATED). This is not a real security assessment.

The checker verifies a structural rubric only:

* FAIL - a required field is missing or blank.
* FLAG - the threat is unknown, or the control is not in the allowed
  list for that threat. A human must review it.
* PASS - all fields present and the control is allowed for the threat.

It never judges how good the written explanation is. People do that.

Run it with:  python3 example.py
Python 3 standard library only.
"""

import sys

# Fields every scenario answer must fill in.
REQUIRED_FIELDS = (
    "name",
    "lesson_section",
    "asset",
    "threat",
    "control",
    "residual_risk",
)

# Small, explicit table: threat -> controls that address that threat.
# Keys and values are stored already normalised (lower case, no padding).
THREAT_CONTROLS = {
    "data exposure": {"access control", "encryption at rest",
                      "data minimisation"},
    "unauthenticated access": {"enable authentication",
                               "network restriction"},
    "credential leak": {"secret store", "key rotation"},
}

# Three FICTIONAL scenarios. Each one names an exact heading of the lesson
# README. "Riverbend Clinic" is an invented organisation.
SCENARIOS = [
    {
        "name": "FICTIONAL: patient CSV uploaded to the workspace",
        "lesson_section": "2.3 Loading the Dataset",
        "asset": "heart-failure patient records (CSV dataset)",
        "threat": "data exposure",
        "control": "access control",
        "residual_risk": "a workspace member with read access can still "
                         "export the data (SIMULATED, described only)",
    },
    {
        "name": "FICTIONAL: model endpoint deployed by Riverbend Clinic",
        "lesson_section": "3.1 Model deployment",
        "asset": "deployed heart-failure prediction endpoint",
        "threat": "unauthenticated access",
        "control": "enable authentication",
        "residual_risk": "a holder of a valid key can still send requests "
                         "(SIMULATED, described only)",
    },
    {
        "name": "FICTIONAL: api_key pasted into a shared consume script",
        "lesson_section": "3.2 Endpoint consumption",
        "asset": "endpoint primary key (api_key)",
        "threat": "credential leak",
        "control": "secret store",
        "residual_risk": "the key is exposed in memory while the script "
                         "runs (SIMULATED, described only)",
    },
]


def normalise(value):
    """Return value stripped and lower-cased, or "" if it is not a string.

    This is the boundary policy (see Q3): case and surrounding spaces do
    not matter, and a whitespace-only value counts as blank.
    """
    if not isinstance(value, str):
        return ""
    return value.strip().lower()


def check_scenario(scenario):
    """Check one scenario against the structural rubric.

    Args:
        scenario (dict): a scenario with the REQUIRED_FIELDS. Extra keys
            are ignored.

    Returns:
        tuple: (status, reasons). status is "PASS", "FAIL" or "FLAG";
        reasons is a list of strings (empty for PASS).

    Raises:
        TypeError: if scenario is not a dict.
    """
    if not isinstance(scenario, dict):
        raise TypeError("scenario must be a dict, got "
                        + type(scenario).__name__)

    # Rule 1: every required field must be present and non-blank.
    reasons = []
    for field in REQUIRED_FIELDS:
        if normalise(scenario.get(field)) == "":
            reasons.append("missing or blank field: " + field)
    if reasons:
        return "FAIL", reasons

    # Rule 2: the threat must be known and the control allowed for it.
    threat = normalise(scenario["threat"])
    control = normalise(scenario["control"])
    if threat not in THREAT_CONTROLS:
        return "FLAG", ["unknown threat '" + threat
                        + "': needs human review"]
    if control not in THREAT_CONTROLS[threat]:
        return "FLAG", ["control '" + control + "' is not listed for "
                        "threat '" + threat + "': needs human review"]
    return "PASS", []


def without_field(scenario, field):
    """Return a copy of scenario with one field removed."""
    copy = dict(scenario)
    copy.pop(field, None)
    return copy


def with_field(scenario, field, value):
    """Return a copy of scenario with one field replaced."""
    copy = dict(scenario)
    copy[field] = value
    return copy


# Rubric demo: one complete scenario and two derived copies.
RUBRIC_DEMO = [
    ("complete scenario", SCENARIOS[0]),
    ("asset removed", without_field(SCENARIOS[0], "asset")),
    ("mismatched control", with_field(SCENARIOS[0], "control",
                                      "key rotation")),
]

# Q1 input: the endpoint scenario with a control meant for a different
# threat (key rotation answers credential leak, not unauthenticated access).
Q1_SCENARIO = with_field(SCENARIOS[1], "control", "key rotation")

# Q2 input: a broken answer where the asset is only spaces.
Q2_SCENARIO = with_field(SCENARIOS[2], "asset", "   ")

# Q3 inputs: three boundary probes, in this order.
Q3_PROBES = [
    with_field(SCENARIOS[0], "control", "   "),
    with_field(with_field(SCENARIOS[0], "threat", "  Data Exposure "),
               "control", "ACCESS CONTROL"),
    with_field(SCENARIOS[0], "threat", "model theft"),
]


def q1_check():
    """Compute the real answer to Q1 by running the checker."""
    status, _ = check_scenario(Q1_SCENARIO)
    return status


def q2_check():
    """Compute the real answer to Q2: the field named in the FAIL reason."""
    status, reasons = check_scenario(Q2_SCENARIO)
    if status != "FAIL" or len(reasons) != 1:
        return "unexpected: " + status + " " + repr(reasons)
    return reasons[0].split(": ", 1)[1]


def q3_check():
    """Compute the real answer to Q3: the verdict for each probe."""
    return tuple(check_scenario(probe)[0] for probe in Q3_PROBES)


APPLIED_QUESTIONS = [
    {
        "id": "Q1",
        "kind": "predict",
        "question": "What status does check_scenario return for the "
                    "'3.1 Model deployment' scenario if its control is "
                    "changed to 'key rotation'?",
        "expected_answer": "FLAG",
        "rationale": "All fields are filled, so it cannot FAIL. "
                     "'key rotation' is allowed only for 'credential "
                     "leak', not for 'unauthenticated access', so the "
                     "control does not match the threat and a human must "
                     "review it.",
        "check": q1_check,
    },
    {
        "id": "Q2",
        "kind": "diagnose",
        "question": "The '3.2 Endpoint consumption' scenario with asset "
                    "set to three spaces returns FAIL. Which field "
                    "causes it?",
        "expected_answer": "asset",
        "rationale": "normalise() strips spaces, so '   ' becomes '' and "
                     "counts as blank. Every other field is filled, so "
                     "asset is the only reason given.",
        "check": q2_check,
    },
    {
        "id": "Q3",
        "kind": "boundary",
        "question": "Policy check: what is returned for (a) a whitespace-"
                    "only control, (b) threat '  Data Exposure ' with "
                    "control 'ACCESS CONTROL', (c) unknown threat "
                    "'model theft'?",
        "expected_answer": ("FAIL", "PASS", "FLAG"),
        "rationale": "Chosen policy: values are compared after strip() "
                     "and lower(). Blank after stripping means missing "
                     "(FAIL); case and padding are ignored (PASS); a "
                     "threat not in THREAT_CONTROLS cannot be checked "
                     "automatically, so it goes to human review (FLAG).",
        "check": q3_check,
    },
]


def main():
    """Print scenarios, the rubric demo and the applied questions.

    Returns 0 if every applied-question check matches, otherwise 1.
    """
    print("R39-T050 security-scenario rubric")
    print("All scenarios are FICTIONAL; cloud behaviour is SIMULATED "
          "(described only).")
    print()
    print("Scenarios")
    for number, scenario in enumerate(SCENARIOS, start=1):
        status, _ = check_scenario(scenario)
        print(str(number) + ". [" + status + "] " + scenario["name"])
        print("   lesson section: " + scenario["lesson_section"])
        print("   asset: " + scenario["asset"])
        print("   threat: " + scenario["threat"]
              + " | control: " + scenario["control"])
        print("   residual risk: " + scenario["residual_risk"])
    print()
    print("Rubric demo")
    for label, scenario in RUBRIC_DEMO:
        status, reasons = check_scenario(scenario)
        print("- " + label + ": " + status)
        for reason in reasons:
            print("    reason: " + reason)
    print()
    print("Applied questions")
    all_ok = True
    for item in APPLIED_QUESTIONS:
        computed = item["check"]()
        ok = computed == item["expected_answer"]
        all_ok = all_ok and ok
        print(item["id"] + " (" + item["kind"] + "): " + item["question"])
        print("   expected: " + str(item["expected_answer"]))
        print("   computed: " + str(computed))
        print("   rationale: " + item["rationale"])
        print("   check: " + ("OK" if ok else "MISMATCH"))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
