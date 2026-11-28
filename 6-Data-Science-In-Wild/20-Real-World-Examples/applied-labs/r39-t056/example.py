"""SIMULATION / MOCK: Structural rubric checker for security scenarios.

This teaching example uses Python's standard library only and small local
fixtures. It checks structural rules only; a human reviewer still judges
whether the student's residual-risk explanation makes sense in practice.
"""

# Required fields that every security scenario dictionary must contain.
REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

# Mapping from each simulated threat name to acceptable simulated controls.
THREAT_CONTROLS = {
    "unauthorized_pii_access": {
        "role_based_access_control",
        "column_encryption",
    },
    "training_data_poisoning": {
        "dataset_checksum_verification",
        "signed_data_manifest",
    },
    "api_denial_of_service": {
        "rate_limiting_and_quotas",
        "request_throttling",
    },
}

# Three fictional local fixtures tied to sections of Lesson 20:
# 1) Complete scenario -> "pass"
# 2) Missing asset -> "fail"
# 3) Control unrelated to the named threat -> "review"
SCENARIOS = [
    {
        "name": "banking_fraud_pii_access",
        "lesson_section": "Data Science + Industry",
        "asset": "banking_fraud_feature_store",
        "threat": "unauthorized_pii_access",
        "control": "role_based_access_control",
        "residual_risk": (
            "Low: compromised service tokens could still read allowed rows; "
            "mitigate with short token expiry and audit alerts."
        ),
    },
    {
        "name": "research_dataset_missing_asset",
        "lesson_section": "Data Science + Research",
        "asset": "",
        "threat": "training_data_poisoning",
        "control": "dataset_checksum_verification",
        "residual_risk": (
            "Medium: checksums detect edits after collection, not "
            "pre-existing subgroup bias in the source data."
        ),
    },
    {
        "name": "sustainability_api_mismatched_control",
        "lesson_section": "Data Science + Sustainability",
        "asset": "planetary_api_query_gateway",
        "threat": "api_denial_of_service",
        "control": "dataset_checksum_verification",
        "residual_risk": (
            "High: file checksums do not stop automated traffic floods "
            "from exhausting the API gateway."
        ),
    },
]


def check_baseline(scenario):
    """Baseline checker implemented in one function before refactoring.

    Returns:
        "fail" if any required field (including asset) is missing or blank,
        "review" if the control does not match the named threat, or
        "pass" if all fields are present and the control matches the threat.
    """
    # Step 1: Make sure every required field exists and has non-empty text.
    for field in REQUIRED_FIELDS:
        value = scenario.get(field)
        if not isinstance(value, str) or not value.strip():
            return "fail"

    # Step 2: Look up valid controls for the named threat.
    threat = scenario["threat"].strip()
    control = scenario["control"].strip()
    allowed_controls = THREAT_CONTROLS.get(threat, set())

    # Step 3: Flag unrelated controls (or unknown threats) for human review.
    if control not in allowed_controls:
        return "review"

    # Step 4: Structural checks passed.
    return "pass"


def has_missing_fields(scenario):
    """Extracted helper: return True if any required field is missing or blank."""
    for field in REQUIRED_FIELDS:
        value = scenario.get(field)
        if not isinstance(value, str) or not value.strip():
            return True
    return False


def check_scenario(scenario):
    """Refactored rubric checker using has_missing_fields().

    Keeps the exact same contract and return values ("pass", "fail", "review")
    as check_baseline().
    """
    # Fail immediately if any required structural field is missing or empty.
    if has_missing_fields(scenario):
        return "fail"

    # Check whether the chosen control is valid for the named threat.
    threat = scenario["threat"].strip()
    control = scenario["control"].strip()
    allowed_controls = THREAT_CONTROLS.get(threat, set())

    if control not in allowed_controls:
        return "review"

    return "pass"


def evaluate_all(scenarios):
    """Run both baseline and refactored checkers on a list of scenarios."""
    results = []
    for scenario in scenarios:
        results.append(
            {
                "name": scenario.get("name", "unnamed"),
                "lesson_section": scenario.get("lesson_section", ""),
                "baseline": check_baseline(scenario),
                "refactored": check_scenario(scenario),
            }
        )
    return results


if __name__ == "__main__":
    # Print each fictional fixture result clearly labeled as a simulation.
    print("SIMULATION / MOCK: Security-Scenario Structural Rubric Checker")
    for item in evaluate_all(SCENARIOS):
        print(
            f"- {item['name']} ({item['lesson_section']}): "
            f"baseline={item['baseline']}, refactored={item['refactored']}"
        )
