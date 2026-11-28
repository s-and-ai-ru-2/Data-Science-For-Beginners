"""Chart-data consistency experiment using Python standard library only.

SIMULATION / MOCK NOTE:
This module builds small in-memory category summaries from synthetic Python
lists. It does not load real-world datasets, render graphics, train models, or
make claims about real-world model accuracy, hardware speed, or cloud behavior.
"""


def validate_rows(rows):
    """Ensure every row has a clean, non-empty string category label."""
    cleaned_rows = []
    for row in rows:
        # Boundary policy: reject missing or blank labels instead of hiding them in "other".
        if not isinstance(row, str) or not row.strip():
            raise ValueError(
                "Invalid row label: missing or blank category labels are rejected."
            )
        cleaned_rows.append(row.strip())
    return cleaned_rows


def verify_chart_consistency(rows_slice, labels, counts, displayed_total):
    """Check that labels, counts, and displayed_total match the exact same data slice."""
    cleaned_slice = validate_rows(rows_slice)
    issues = []

    # Build expected counts directly from the slice.
    expected_map = {}
    for item in cleaned_slice:
        expected_map[item] = expected_map.get(item, 0) + 1

    # Check 1: labels and counts must have equal length and unique labels.
    if len(labels) != len(counts):
        issues.append(
            f"length_mismatch: {len(labels)} labels vs {len(counts)} counts"
        )
    if len(set(labels)) != len(labels):
        issues.append("duplicate_labels: labels must be unique")

    # Check 2: label-to-count pairs must match the slice counts.
    if not issues:
        actual_map = dict(zip(labels, counts))
        if actual_map != expected_map:
            issues.append(
                f"category_count_mismatch: chart={actual_map} vs slice={expected_map}"
            )

    # Check 3: counts must sum to the slice size and match displayed_total.
    counts_sum = sum(counts)
    slice_total = len(cleaned_slice)
    if counts_sum != slice_total:
        issues.append(
            f"counts_sum_mismatch: sum(counts)={counts_sum} vs slice_total={slice_total}"
        )
    if displayed_total != counts_sum or displayed_total != slice_total:
        issues.append(
            f"displayed_total_mismatch: displayed_total={displayed_total} "
            f"does not match filtered slice total={slice_total}"
        )

    return {
        "consistent": len(issues) == 0,
        "issues": issues,
        "expected_total": slice_total,
        "displayed_total": displayed_total,
    }


def build_category_summary(rows, selected_categories=None):
    """Count rows by category, optionally filter, and verify chart-data consistency."""
    cleaned_rows = validate_rows(rows)

    # Apply optional category filter.
    if selected_categories is not None:
        if len(selected_categories) == 0:
            raise ValueError("selected_categories cannot be empty when provided.")
        available = set(cleaned_rows)
        filter_set = []
        for cat in selected_categories:
            if not isinstance(cat, str) or not cat.strip():
                raise ValueError("Filter categories must be non-empty strings.")
            clean_cat = cat.strip()
            if clean_cat not in available:
                raise ValueError(
                    f"Unknown filter category '{clean_cat}' not found in input rows."
                )
            filter_set.append(clean_cat)
        allowed = set(filter_set)
        rows_slice = [item for item in cleaned_rows if item in allowed]
    else:
        rows_slice = list(cleaned_rows)

    # Count occurrences per category in the active slice.
    counts_map = {}
    for item in rows_slice:
        counts_map[item] = counts_map.get(item, 0) + 1

    # Keep alphabetical label order so output is deterministic.
    labels = sorted(counts_map.keys())
    counts = [counts_map[label] for label in labels]
    total = sum(counts)

    # Verify labels, counts, and displayed total come from the exact same slice.
    check = verify_chart_consistency(rows_slice, labels, counts, total)
    if not check["consistent"]:
        raise AssertionError(f"Consistency check failed: {check['issues']}")

    return {
        "rows_slice": rows_slice,
        "labels": labels,
        "counts": counts,
        "category_counts": {label: counts_map[label] for label in labels},
        "total": total,
        "filter": list(selected_categories) if selected_categories is not None else None,
        "consistent": check["consistent"],
    }


def check_q1_predict_output():
    """Q1 (Predict an output): rows A,B,B,C filtered to B/C -> B=2, C=1, total=3."""
    predicted = {"labels": ["B", "C"], "counts": [2, 1], "total": 3}
    actual = build_category_summary(["A", "B", "B", "C"], selected_categories=["B", "C"])
    passed = (
        actual["labels"] == predicted["labels"]
        and actual["counts"] == predicted["counts"]
        and actual["total"] == predicted["total"]
        and actual["consistent"]
    )
    return {
        "question": "What is the summary for rows ['A', 'B', 'B', 'C'] filtered to ['B', 'C']?",
        "answer": "labels=['B', 'C'], counts=[2, 1] (B=2, C=1), total=3.",
        "rationale": (
            "Filtering removes 'A' and keeps ['B', 'B', 'C'], so counts are 2 and 1 "
            "and the total is computed from the filtered slice (3)."
        ),
        "passed": passed,
        "actual": actual,
    }


def check_q2_diagnose_failure():
    """Q2 (Diagnose a failure): stale total=6 after filtering A,A,B,C,C,C to A/B."""
    filtered = build_category_summary(
        ["A", "A", "B", "C", "C", "C"], selected_categories=["A", "B"]
    )
    stale_displayed_total = 6
    diagnosis = verify_chart_consistency(
        filtered["rows_slice"],
        filtered["labels"],
        filtered["counts"],
        stale_displayed_total,
    )
    passed = (
        not diagnosis["consistent"]
        and any("displayed_total_mismatch" in issue for issue in diagnosis["issues"])
    )
    return {
        "question": (
            "A chart filters ['A','A','B','C','C','C'] to ['A','B'], shows A=2 and B=1, "
            "but still displays total=6. What failed?"
        ),
        "answer": (
            "The displayed_total (6) is stale from the unfiltered data, while labels/counts "
            "come from the filtered slice (sum=3)."
        ),
        "rationale": (
            "Keeping an old aggregate total next to filtered bars misleads readers; "
            "labels, counts, and total must all be calculated from the same slice."
        ),
        "passed": passed,
        "diagnosis": diagnosis,
    }


def check_q3_boundary_policy():
    """Q3 (Choose a boundary policy): reject missing/blank row labels with ValueError."""
    rejected_blank = False
    rejected_none = False
    try:
        build_category_summary(["A", ""])
    except ValueError:
        rejected_blank = True

    try:
        build_category_summary(["A", None])
    except ValueError:
        rejected_none = True

    passed = rejected_blank and rejected_none
    return {
        "question": (
            "What should happen when a row has a missing or blank label (None or '')?"
        ),
        "answer": "Policy: reject with ValueError instead of grouping under 'other'.",
        "rationale": (
            "Missing labels signal uncleaned data. Silently relabeling them as 'other' "
            "hides data errors and distorts chart proportions, whereas failing fast "
            "ensures data is cleaned before visualization."
        ),
        "passed": passed,
        "rejected_blank": rejected_blank,
        "rejected_none": rejected_none,
    }


def main():
    """Print the worked fixtures and all three applied-question checks."""
    print("=== SIMULATION / MOCK: Chart-Data Consistency Summary ===")

    # 1. Exact unfiltered fixture.
    full = build_category_summary(["A", "A", "B", "C", "C", "C"])
    print("\n1) Full Fixture:")
    print("   Rows:          ['A', 'A', 'B', 'C', 'C', 'C']")
    print(f"   Labels:        {full['labels']}")
    print(f"   Counts:        {full['counts']}")
    print(f"   Summary map:   {full['category_counts']}")
    print(f"   Total:         {full['total']}")
    print(f"   Consistent:    {full['consistent']}")

    # 2. Exact filtered fixture (A/B).
    filtered = build_category_summary(
        ["A", "A", "B", "C", "C", "C"], selected_categories=["A", "B"]
    )
    print("\n2) Filtered Fixture (A/B):")
    print(f"   Filter:        {filtered['filter']}")
    print(f"   Labels:        {filtered['labels']}")
    print(f"   Counts:        {filtered['counts']}")
    print(f"   Total:         {filtered['total']}")
    print(f"   Consistent:    {filtered['consistent']}")

    # 3. Three applied questions with executable checks.
    print("\n3) Applied Questions & Executable Checks:")
    for idx, res in enumerate(
        [check_q1_predict_output(), check_q2_diagnose_failure(), check_q3_boundary_policy()],
        start=1,
    ):
        print(f"   Q{idx}: {res['question']}")
        print(f"       Answer:    {res['answer']}")
        print(f"       Rationale: {res['rationale']}")
        print(f"       Check OK:  {res['passed']}")


if __name__ == "__main__":
    main()
