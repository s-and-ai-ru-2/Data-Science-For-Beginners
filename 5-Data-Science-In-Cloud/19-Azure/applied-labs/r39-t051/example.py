"""
R39-T051: Security-scenario rubric — boundary-case lesson extension
Lesson: 5-Data-Science-In-Cloud/19-Azure (Data Science in the Cloud: The Azure ML SDK way)

This example creates three fictional security scenarios tied to the Azure ML
SDK lesson.  Each scenario is encoded as a dict with four required fields:
asset, threat, control and residual_risk.

The rubric checker validates:
  - A complete scenario (all four fields non-empty) passes.
  - A scenario missing the 'asset' field fails.
  - A control that is unrelated to its stated threat is flagged for review.

Human review judges the *explanation quality*; the checker only verifies
the stated structural rubric.

Simplifications vs. real Azure ML workflows:
  - No actual Azure subscription, workspace or compute target is used.
  - Threat/control relevance is determined by keyword overlap in the local
    fixture — a real review would require domain-expert judgement.
  - Residual-risk assessment is a free-text field here, whereas a real risk
    register would quantify likelihood and impact.
"""


def validate_scenario(scenario: dict) -> dict:
    """Validate a single security scenario against the structural rubric.

    Parameters
    ----------
    scenario : dict
        Must contain keys: asset, threat, control, residual_risk.

    Returns
    -------
    dict with keys:
        passed : bool   – True only when all structural checks pass.
        errors : list[str] – human-readable error descriptions.
        flags  : list[str] – items flagged for human review.
    """
    errors: list[str] = []
    flags: list[str] = []

    required_fields = ["asset", "threat", "control", "residual_risk"]
    for field in required_fields:
        value = scenario.get(field)
        if not value or (isinstance(value, str) and not value.strip()):
            errors.append(f"Missing or empty required field: '{field}'")

    # If we have both threat and control, check relevance via keyword overlap.
    threat = scenario.get("threat", "")
    control = scenario.get("control", "")
    if threat and control:
        threat_words = set(threat.lower().split())
        control_words = set(control.lower().split())
        # Very small overlap heuristic — boundary decision:
        # at least ONE non-stopword in common, else flag.
        stopwords = {"the", "a", "an", "is", "to", "of", "and", "in", "for",
                     "on", "it", "by", "or", "as", "be", "at", "so", "if",
                     "no", "do", "my", "we", "up", "are", "has", "can",
                     "that", "this", "with", "from", "not"}
        meaningful_threat = threat_words - stopwords
        meaningful_control = control_words - stopwords
        if not meaningful_threat & meaningful_control:
            flags.append(
                "Control appears unrelated to the stated threat — "
                "flagged for human review"
            )

    passed = len(errors) == 0
    return {"passed": passed, "errors": errors, "flags": flags}


def validate_scenarios(scenarios: list[dict]) -> list[dict]:
    """Validate a list of security scenarios."""
    return [validate_scenario(s) for s in scenarios]


# ---------------------------------------------------------------------------
# Fixtures — three fictional scenarios tied to Azure ML lesson content
# ---------------------------------------------------------------------------
COMPLETE_SCENARIO = {
    "asset": "Azure ML training dataset containing patient health records",
    "threat": "Unauthorized data exfiltration from the ML training pipeline",
    "control": "Encrypt data at rest and in transit within the ML pipeline; "
               "restrict access with Azure RBAC",
    "residual_risk": "An insider with legitimate RBAC access could still "
                     "extract records; audit-log monitoring partially "
                     "mitigates this."
}

MISSING_ASSET_SCENARIO = {
    "asset": "",
    "threat": "Model poisoning through adversarial training samples",
    "control": "Input validation on training data ingestion",
    "residual_risk": "Sophisticated adversarial examples may pass validation."
}

UNRELATED_CONTROL_SCENARIO = {
    "asset": "ML model endpoint serving patient risk predictions",
    "threat": "Denial-of-service attack on the prediction endpoint",
    "control": "Annual fire-drill evacuation procedure for the data-center "
               "building",
    "residual_risk": "Endpoint could become unreachable during peak traffic."
}


def demo() -> None:
    """Run the three fixture scenarios and print results."""
    scenarios = [
        ("Complete scenario", COMPLETE_SCENARIO),
        ("Missing-asset scenario", MISSING_ASSET_SCENARIO),
        ("Unrelated-control scenario", UNRELATED_CONTROL_SCENARIO),
    ]
    for label, sc in scenarios:
        result = validate_scenario(sc)
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] {label}")
        for e in result["errors"]:
            print(f"  ERROR: {e}")
        for f in result["flags"]:
            print(f"  FLAG:  {f}")
    print()


if __name__ == "__main__":
    demo()
