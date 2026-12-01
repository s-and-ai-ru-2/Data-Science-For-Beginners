"""Local category summary for the R39-T040 applied lab."""

from collections import Counter


def summarize_categories(rows, selected_categories=None):
    """Count selected categories and calculate their displayed total."""
    if not isinstance(rows, list):
        raise TypeError("Rows must be a list")

    if any(not isinstance(row, str) or not row.strip() for row in rows):
        raise ValueError("Category labels must be non-empty strings")

    if selected_categories is None:
        selected_categories = sorted(set(rows))
    elif not isinstance(selected_categories, list):
        raise TypeError("Selected categories must be a list")

    if any(
        not isinstance(category, str) or not category.strip()
        for category in selected_categories
    ):
        raise ValueError("Selected categories must be non-empty strings")

    counts = Counter(row for row in rows if row in selected_categories)
    labels = sorted(set(selected_categories))
    values = [counts[label] for label in labels]

    return {
        "labels": labels,
        "counts": values,
        "total": sum(values),
    }


def validate_summary(summary):
    """Check that labels, counts and total are internally consistent."""
    if len(summary["labels"]) != len(summary["counts"]):
        raise ValueError("Every label must have exactly one count")

    if summary["total"] != sum(summary["counts"]):
        raise ValueError("Displayed total must equal the sum of counts")

    return True


def main():
    rows = ["A", "A", "B", "C", "C", "C"]

    print("Full category summary:")
    full = summarize_categories(rows)
    for label, count in zip(full["labels"], full["counts"]):
        print(f"{label}={count}")
    print(f"Total={full['total']}")
    print(f"Valid={validate_summary(full)}")

    print("\nFiltered category summary (A/B):")
    filtered = summarize_categories(rows, ["A", "B"])
    for label, count in zip(filtered["labels"], filtered["counts"]):
        print(f"{label}={count}")
    print(f"Total={filtered['total']}")
    print(f"Valid={validate_summary(filtered)}")


if __name__ == "__main__":
    main()
