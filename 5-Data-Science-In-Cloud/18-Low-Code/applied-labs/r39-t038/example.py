"""Local mock rubric checker for fictional low-code cloud scenarios."""

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

THREAT_CONTROL_HINTS = {
    "endpoint": {
        "threat": ("endpoint", "request", "api", "inference"),
        "control": ("authentication", "authenticated", "api key",
                    "key rotation", "rate limit", "monitor", "access"),
    },
    "access": {
        "threat": ("unauthorized", "unauthorised", "access",
                   "credential", "exposure"),
        "control": ("authentication", "authenticated", "role",
                    "permission", "access", "encrypt", "encryption"),
    },
    "compute": {
        "threat": ("compute", "resource", "cost", "quota",
                   "capacity", "overuse"),
        "control": ("quota", "budget", "limit", "monitor",
                    "alert", "scale"),
    },
}


def check_scenario(scenario):
    if not isinstance(scenario, dict):
        raise TypeError("Scenario must be a dictionary")

    missing = [
        field for field in REQUIRED_FIELDS
        if not isinstance(scenario.get(field), str)
        or not scenario[field].strip()
    ]

    if missing:
        return {
            "name": scenario.get("name", "Unnamed scenario"),
            "status": "FAIL",
            "issues": [
                "Missing required field: " + field for field in missing
            ],
        }

    threat = scenario["threat"].lower()
    category = None

    for name, hints in THREAT_CONTROL_HINTS.items():
        if any(word in threat for word in hints["threat"]):
            category = name
            break

    if category is None:
        return {
            "name": scenario.get("name", "Unnamed scenario"),
            "status": "REVIEW",
            "issues": ["Threat category not recognised; human review needed"],
        }

    control = scenario["control"].lower()
    relevant = any(
        word in control
        for word in THREAT_CONTROL_HINTS[category]["control"]
    )

    if not relevant:
        return {
            "name": scenario.get("name", "Unnamed scenario"),
            "status": "REVIEW",
            "issues": [
                "Control may not address the named threat category: "
                + category
            ],
        }

    return {
        "name": scenario.get("name", "Unnamed scenario"),
        "status": "PASS",
        "issues": [],
    }


def main():
    scenarios = [
        {
            "name": "Workspace dataset",
            "asset": "Fictional uploaded training dataset",
            "threat": "Unauthorised access to the uploaded dataset",
            "control": "Require authenticated users and role permissions",
            "residual_risk": "A permitted account could still be misused",
        },
        {
            "name": "Compute cluster",
            "asset": "",
            "threat": "Unapproved compute resource use may increase cost",
            "control": "Set compute quotas and budget alerts",
            "residual_risk": "Alerts may arrive after some usage occurs",
        },
        {
            "name": "Prediction endpoint",
            "asset": "Fictional deployed prediction endpoint",
            "threat": "Unauthorised requests to a public prediction endpoint",
            "control": "Review dashboard colours every week",
            "residual_risk": "Other endpoint risks may remain",
        },
    ]

    for scenario in scenarios:
        result = check_scenario(scenario)
        detail = (
            " - " + "; ".join(result["issues"])
            if result["issues"] else ""
        )
        print(f"{result['name']}: {result['status']}{detail}")

    print("Recovery: adding the missing asset and checking again")
    recovered = dict(scenarios[1])
    recovered["asset"] = "Fictional cloud compute cluster"
    result = check_scenario(recovered)
    print(f"{result['name']} after recovery: {result['status']}")


if __name__ == "__main__":
    main()
