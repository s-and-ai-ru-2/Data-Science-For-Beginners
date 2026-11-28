"""Minimal runnable example of chart-data consistency (R39-T060).

SIMULATION / MOCK NOTE:
This script uses tiny synthetic Python lists and the standard library only.
It does not load real-world datasets, plot graphics, train models, or make
claims about real-world model accuracy, hardware speed, or cloud behavior.

Public Input / Output -> Lesson Concept Mapping:
- Input  `rows`:                Raw item records before grouping (like rows in birds.csv).
- Input  `selected_categories`: Category filter applied before plotting, like filtering birds.
- Output `labels`:              Category names on the bar-chart axis (e.g. bird Category).
- Output `counts`:              Quantities counted per category (bar heights / lengths).
- Output `total`:               Aggregate total quantity across the active filtered slice.
- Output `consistent`:          Honest-chart check proving labels, counts, and total match.
"""


def verify_chart_consistency(rows_slice, labels, counts, displayed_total):
    """Verify that labels, counts, and displayed_total come from the same slice."""
    # Count the true quantity of each category in the active slice.
    expected = {}
    for item in rows_slice:
        expected[item] = expected.get(item, 0) + 1

    # Labels and counts must align 1-to-1 with no duplicates or missing pairs.
    if len(labels) != len(counts) or len(set(labels)) != len(labels):
        return False

    if dict(zip(labels, counts)) != expected:
        return False

    # Displayed total must equal both sum(counts) and the active slice size.
    if sum(counts) != displayed_total or displayed_total != len(rows_slice):
        return False

    return True


def summarize_categories(rows, selected_categories=None):
    """Build a minimal category summary (labels, counts, total, consistent)."""
    # Clean-input guard: reject missing or blank category labels.
    cleaned_rows = []
    for row in rows:
        if not isinstance(row, str) or not row.strip():
            raise ValueError("Each row must be a non-empty category string.")
        cleaned_rows.append(row.strip())

    # Apply optional category filter so quantities reflect only selected groups.
    if selected_categories is not None:
        if len(selected_categories) == 0:
            raise ValueError("selected_categories cannot be an empty list.")
        available = set(cleaned_rows)
        allowed = set()
        for category in selected_categories:
            if not isinstance(category, str) or not category.strip():
                raise ValueError("Filter categories must be non-empty strings.")
            clean_cat = category.strip()
            if clean_cat not in available:
                raise ValueError(f"Unknown category in filter: '{clean_cat}'.")
            allowed.add(clean_cat)
        rows_slice = [item for item in cleaned_rows if item in allowed]
    else:
        rows_slice = cleaned_rows

    # Group and count quantities for each category in the active slice.
    counts_by_label = {}
    for item in rows_slice:
        counts_by_label[item] = counts_by_label.get(item, 0) + 1

    labels = sorted(counts_by_label.keys())
    counts = [counts_by_label[label] for label in labels]
    total = sum(counts)

    # Confirm labels, counts, and displayed total all match rows_slice.
    consistent = verify_chart_consistency(rows_slice, labels, counts, total)
    if not consistent:
        raise AssertionError("Chart summary failed consistency check.")

    return {
        "labels": labels,
        "counts": counts,
        "total": total,
        "consistent": consistent,
    }


def main():
    """Run and print the exact worked examples for R39-T060."""
    print("=== SIMULATION / MOCK: Visualizing Quantities Summary ===")

    rows = ["A", "A", "B", "C", "C", "C"]

    full = summarize_categories(rows)
    print("\n1) Unfiltered summary:")
    print(f"   rows       = {rows}")
    print(f"   labels     = {full['labels']}")
    print(f"   counts     = {full['counts']}")
    print(f"   total      = {full['total']}")
    print(f"   consistent = {full['consistent']}")

    filtered = summarize_categories(rows, selected_categories=["A", "B"])
    print("\n2) Filtered summary (selected_categories = ['A', 'B']):")
    print(f"   labels     = {filtered['labels']}")
    print(f"   counts     = {filtered['counts']}")
    print(f"   total      = {filtered['total']}")
    print(f"   consistent = {filtered['consistent']}")


if __name__ == "__main__":
    main()
