"""
R39-T053: Group-metric comparison — compare two approaches
Lesson: 1-Introduction/02-ethics (Introduction to Data Ethics)

This example calculates outcome rates for two fictional groups and reports
sample counts alongside rates.  It does NOT infer causation from the
difference.

Documented contract:
  - Group A outcomes [1,0] and B [1,1,0,0] both have rate 0.5 but different n.
  - An empty group is undefined (not rate 0).

Focus: Compare the direct implementation with a simpler independent
calculation using an explicit expected-result table, using identical inputs.

Simplifications:
  - Outcomes are binary (0 or 1) — real fairness metrics may be continuous.
  - No confidence intervals — a real analysis would account for small-n
    uncertainty.
  - No causal inference — the rate difference alone cannot establish cause.
"""


class EmptyGroupError(Exception):
    """Raised when a group has no outcomes (rate is undefined)."""
    pass


def outcome_rate(outcomes: list) -> dict:
    """Calculate the outcome rate for a single group.

    Parameters
    ----------
    outcomes : list of int (0 or 1)
        Binary outcomes for the group.

    Returns
    -------
    dict with keys:
        rate : float – proportion of positive outcomes (1s)
        n    : int   – sample size

    Raises
    ------
    EmptyGroupError
        If outcomes is empty (rate is undefined, not 0).
    """
    if not outcomes:
        raise EmptyGroupError(
            "An empty group has an undefined rate (not 0)"
        )
    n = len(outcomes)
    positive = sum(outcomes)
    return {"rate": positive / n, "n": n}


def compare_groups(group_a: list, group_b: list) -> dict:
    """Compare outcome rates of two groups (direct implementation).

    Returns
    -------
    dict with keys:
        group_a : dict – {rate, n}
        group_b : dict – {rate, n}
        rate_difference : float – group_a rate minus group_b rate
        note : str – causal-inference disclaimer
    """
    a = outcome_rate(group_a)
    b = outcome_rate(group_b)
    return {
        "group_a": a,
        "group_b": b,
        "rate_difference": a["rate"] - b["rate"],
        "note": "Rate difference does not imply causation. "
                "Sample sizes differ — interpret with caution.",
    }


def independent_calculation(group_a: list, group_b: list) -> dict:
    """Simpler independent calculation for verification.

    Uses explicit arithmetic rather than the outcome_rate helper,
    serving as a cross-check on the main implementation.
    """
    if not group_a or not group_b:
        raise EmptyGroupError("Both groups must be non-empty")
    rate_a = sum(group_a) / len(group_a)
    rate_b = sum(group_b) / len(group_b)
    return {
        "rate_a": rate_a,
        "n_a": len(group_a),
        "rate_b": rate_b,
        "n_b": len(group_b),
        "rate_difference": rate_a - rate_b,
    }


# ---------------------------------------------------------------------------
# Expected-result table (explicit fixture for cross-checking)
# ---------------------------------------------------------------------------
EXPECTED_RESULTS = {
    "group_a_outcomes": [1, 0],
    "group_b_outcomes": [1, 1, 0, 0],
    "expected_rate_a": 0.5,
    "expected_rate_b": 0.5,
    "expected_n_a": 2,
    "expected_n_b": 4,
    "expected_rate_difference": 0.0,
}


def demo() -> None:
    """Run the documented fixture with both approaches."""
    a = EXPECTED_RESULTS["group_a_outcomes"]
    b = EXPECTED_RESULTS["group_b_outcomes"]

    print("=== Direct implementation ===")
    result = compare_groups(a, b)
    print(f"  Group A: rate={result['group_a']['rate']}, n={result['group_a']['n']}")
    print(f"  Group B: rate={result['group_b']['rate']}, n={result['group_b']['n']}")
    print(f"  Rate difference: {result['rate_difference']}")
    print(f"  Note: {result['note']}")
    print()

    print("=== Independent calculation (cross-check) ===")
    check = independent_calculation(a, b)
    print(f"  Rate A={check['rate_a']}, n={check['n_a']}")
    print(f"  Rate B={check['rate_b']}, n={check['n_b']}")
    print(f"  Rate difference: {check['rate_difference']}")
    print()

    print("=== Empty group → undefined ===")
    try:
        outcome_rate([])
    except EmptyGroupError as e:
        print(f"  Caught: {e}")
    print()


if __name__ == "__main__":
    demo()
