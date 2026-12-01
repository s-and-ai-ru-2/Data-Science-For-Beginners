def summarize_outcomes(outcomes):
    """Summarize binary outcomes using the group's actual sample size."""
    if any(value not in (0, 1) for value in outcomes):
        raise ValueError("Outcomes must contain only 0 or 1")

    n = len(outcomes)
    successes = sum(outcomes)
    rate = successes / n if n else None

    return {
        "successes": successes,
        "n": n,
        "rate": rate,
    }


def format_summary(group_name, outcomes):
    result = summarize_outcomes(outcomes)
    rate_text = (
        f"{result['rate']:.2f}"
        if result["rate"] is not None
        else "undefined"
    )
    return (
        f"{group_name}: successes={result['successes']}, "
        f"n={result['n']}, rate={rate_text}"
    )


def main():
    fixtures = [
        ("Group A", [1, 0]),
        ("Group B", [1, 1, 0, 0]),
        ("Group Empty", []),
    ]

    for name, outcomes in fixtures:
        print(format_summary(name, outcomes))

    print(
        "Interpretation: Equal observed rates do not establish "
        "equal population outcomes or causation."
    )


if __name__ == "__main__":
    main()
