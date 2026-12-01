"""Local category summary and controlled evaluation experiment."""

from collections import Counter


def summarize_categories(rows, selected_categories=None):
    """Return aligned category counts and the total displayed count."""
    if not isinstance(rows, list):
        raise TypeError("Rows must be a list")

    if any(not isinstance(row, str) or not row.strip() for row in rows):
        raise ValueError("Every row must contain a non-empty category label")

    if selected_categories is None:
        selected_categories = sorted(set(rows))
    else:
        if not isinstance(selected_categories, list):
            raise TypeError("Selected categories must be a list")
        if any(not isinstance(item, str) or not item.strip()
               for item in selected_categories):
            raise ValueError("Category labels must be non-empty strings")

    counts = Counter(row for row in rows if row in selected_categories)
    labels = sorted(set(selected_categories))

    result = {
        "labels": labels,
        "counts": [counts[label] for label in labels],
        "total": sum(counts[label] for label in labels),
    }

    return result


def evaluate_configurations():
    """Compare three local fixture sizes using count consistency."""
    fixtures = {
        "small (3 rows)": ["A", "A", "B"],
        "medium (6 rows)": ["A", "A", "B", "C", "C", "C"],
        "filtered (3 rows)": ["A", "A", "B"],
    }

    for name, rows in fixtures.items():
        if name == "filtered (3 rows)":
            result = summarize_categories(rows, ["A", "B"])
        else:
            result = summarize_categories(rows)

        correct = result["total"] == len(rows)
        print(
            f"{name}: rows={len(rows)}, "
            f"categories={len(result['labels'])}, "
            f"total={result['total']}, "
            f"correct={correct}"
        )


def main():
    rows = ["A", "A", "B", "C", "C", "C"]

    print("Full category summary:")
    result = summarize_categories(rows)
    for label, count in zip(result["labels"], result["counts"]):
        print(f"{label}={count}")
    print(f"Total={result['total']}")

    print("\nFiltered category summary (A/B):")
    filtered = summarize_categories(rows, ["A", "B"])
    for label, count in zip(filtered["labels"], filtered["counts"]):
        print(f"{label}={count}")
    print(f"Total={filtered['total']}")

    print("\nControlled configuration comparison:")
    evaluate_configurations()


if __name__ == "__main__":
    main()
