"""
R39-T055: Security-scenario rubric — offline service adapter
Lesson: 4-Data-Science-Lifecycle/14-Introduction

This example creates three fictional security scenarios tied to the Data
Science Lifecycle lesson.  Each scenario has asset, threat, control and
residual_risk fields.  A rubric checker validates structural completeness.

Focus: Put the external dependency behind a callable interface and supply
the deterministic local adapter.  Identify which real-service behavior this
mock does not establish.

The "external dependency" is a risk-assessment service that would, in
production, call out to a threat-intelligence API.  Here we provide:
  - RiskAssessor (abstract interface)
  - LocalRiskAssessor (deterministic local adapter for testing)

What the mock does NOT establish:
  - Real threat-intelligence feed currency (the local adapter uses static data).
  - Network latency / timeout behavior.
  - Authentication / authorization flows to the real service.
  - Rate limiting or quota enforcement.

Simplifications:
  - No actual lifecycle pipeline is orchestrated.
  - Scenarios are string-based fixtures, not drawn from a live data source.
  - The rubric checker uses keyword overlap — a real review needs domain
    experts.
"""

from abc import ABC, abstractmethod


class RiskAssessor(ABC):
    """Abstract interface for a risk-assessment service.

    In production this would call an external threat-intelligence API.
    For testing we supply a deterministic local adapter.
    """

    @abstractmethod
    def assess(self, scenario: dict) -> dict:
        """Assess a security scenario.

        Parameters
        ----------
        scenario : dict with keys asset, threat, control, residual_risk

        Returns
        -------
        dict with keys:
            complete : bool
            issues   : list[str]
            flags    : list[str]
        """
        ...


class LocalRiskAssessor(RiskAssessor):
    """Deterministic local adapter — no network, no external service.

    Limitations compared to a real service:
      - Uses static keyword matching, not live threat-intelligence feeds.
      - Cannot assess threat severity or likelihood quantitatively.
      - No authentication, rate limiting or timeout behavior.
    """

    REQUIRED_FIELDS = ["asset", "threat", "control", "residual_risk"]
    STOPWORDS = frozenset({
        "the", "a", "an", "is", "to", "of", "and", "in", "for", "on",
        "it", "by", "or", "as", "be", "at", "so", "if", "no", "do",
        "my", "we", "up", "are", "has", "can", "that", "this", "with",
        "from", "not",
    })

    def assess(self, scenario: dict) -> dict:
        issues: list[str] = []
        flags: list[str] = []

        # Check required fields
        for field in self.REQUIRED_FIELDS:
            value = scenario.get(field)
            if not value or (isinstance(value, str) and not value.strip()):
                issues.append(f"Missing or empty required field: '{field}'")

        # Check threat-control relevance
        threat = scenario.get("threat", "")
        control = scenario.get("control", "")
        if threat and control:
            threat_words = set(threat.lower().split()) - self.STOPWORDS
            control_words = set(control.lower().split()) - self.STOPWORDS
            if threat_words and control_words:
                if not threat_words & control_words:
                    flags.append(
                        "Control appears unrelated to the stated threat — "
                        "flagged for human review"
                    )

        complete = len(issues) == 0
        return {"complete": complete, "issues": issues, "flags": flags}


def validate_scenarios(assessor: RiskAssessor,
                       scenarios: list[dict]) -> list[dict]:
    """Validate a list of scenarios using the given assessor."""
    return [assessor.assess(s) for s in scenarios]


# ---------------------------------------------------------------------------
# Fixtures — three fictional scenarios tied to Data Science Lifecycle lesson
# ---------------------------------------------------------------------------
COMPLETE_SCENARIO = {
    "asset": "Customer churn prediction model and training pipeline",
    "threat": "Training data poisoning through corrupted pipeline inputs",
    "control": "Input validation and checksums on pipeline data ingestion; "
               "anomaly detection on training data distributions",
    "residual_risk": "Sophisticated poisoning that mimics valid distributions "
                     "may evade automated checks; periodic human review "
                     "of model performance drift is recommended."
}

MISSING_ASSET_SCENARIO = {
    "asset": "",
    "threat": "Unauthorized access to the model serving endpoint",
    "control": "API key authentication and rate limiting on endpoint",
    "residual_risk": "Stolen API keys could bypass rate limiting."
}

UNRELATED_CONTROL_SCENARIO = {
    "asset": "Real-time fraud detection model serving predictions",
    "threat": "Model latency degradation under high-traffic load",
    "control": "Annual employee background-check policy for new hires",
    "residual_risk": "Response times may exceed SLA during peak periods."
}


def demo() -> None:
    """Run the three fixture scenarios using the local adapter."""
    assessor = LocalRiskAssessor()
    scenarios = [
        ("Complete scenario", COMPLETE_SCENARIO),
        ("Missing-asset scenario", MISSING_ASSET_SCENARIO),
        ("Unrelated-control scenario", UNRELATED_CONTROL_SCENARIO),
    ]
    for label, sc in scenarios:
        result = assessor.assess(sc)
        status = "PASS" if result["complete"] else "FAIL"
        print(f"[{status}] {label}")
        for issue in result["issues"]:
            print(f"  ISSUE: {issue}")
        for flag in result["flags"]:
            print(f"  FLAG:  {flag}")
    print()
    print("--- Mock limitations ---")
    print("The LocalRiskAssessor does NOT establish:")
    print("  - Real threat-intelligence feed currency")
    print("  - Network latency / timeout behavior")
    print("  - Authentication / authorization flows")
    print("  - Rate limiting or quota enforcement")


if __name__ == "__main__":
    demo()
