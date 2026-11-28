"""SIMULATION / MOCK: Chart-data consistency checker for category summaries.

This worked example uses Python's standard library only and small local
fixtures. It demonstrates how labels, per-category counts, and displayed
totals stay consistent when summarizing or filtering the same dataset.
"""

# Worked example fixture: 6 rows across three categories (A, B, C).
SAMPLE_ROWS = ["A", "A", "B", "C", "C", "C"]
SAMPLE_FILTER = ["A", "B"]


def build_category_summary(rows, selected_categories=None):
    """Build a summary dict (labels, counts, total) from category rows.

    If selected_categories is provided, filter rows to those categories first
    so labels, counts, and total are all computed from the exact same slice.
    """
    if selected_categories is None:
        active_rows = list(rows)
    else:
        allowed = set(selected_categories)
        active_rows = [row for row in rows if row in allowed]

    # Count occurrences of each category in active_rows, preserving order.
    counts_by_label = {}
    for category in active_rows:
        counts_by_label[category] = counts_by_label.get(category, 0) + 1

    labels = list(counts_by_label.keys())
    counts = list(counts_by_label.values())
    total = len(active_rows)

    return {
        "rows": active_rows,
        "labels": labels,
        "counts": counts,
        "by_category": counts_by_label,
        "total": total,
    }


def find_consistency_errors(summary):
    """Return a list of consistency errors found in a summary dictionary.

    Checks that:
    1. Labels and counts have matching length and no duplicate labels.
    2. Labels and counts match the actual category counts from summary["rows"].
    3. The counts add up to the displayed total.
    4. The displayed total equals the number of rows in the same data slice.
    """
    errors = []
    rows = summary.get("rows")
    labels = summary.get("labels")
    counts = summary.get("counts")
    total = summary.get("total")
    by_category = summary.get("by_category")

    if not isinstance(rows, list) or not isinstance(labels, list) or not isinstance(counts, list):
        return ["Summary must contain list fields: rows, labels, counts."]

    if len(labels) != len(counts):
        errors.append("Length of labels does not match length of counts.")

    if len(set(labels)) != len(labels):
        errors.append("Labels contain duplicate category names.")

    # Recompute expected counts directly from the underlying active rows.
    expected_map = {}
    for category in rows:
        expected_map[category] = expected_map.get(category, 0) + 1

    if labels != list(expected_map.keys()):
        errors.append("Labels do not match the categories counted in rows.")

    if counts != list(expected_map.values()):
        errors.append("Counts do not match the per-category counts in rows.")

    if by_category is not None and by_category != expected_map:
        errors.append("by_category mapping does not match counted rows.")

    if sum(counts) != total:
        errors.append("Displayed total does not equal the sum of counts.")

    if total != len(rows):
        errors.append("Displayed total does not match the number of active rows.")

    return errors


def is_consistent(summary):
    """Return True when labels, counts, and total all match the same data."""
    return len(find_consistency_errors(summary)) == 0


if __name__ == "__main__":
    print("SIMULATION / MOCK: Worked Chart-Data Consistency Example")

    # 1. Unfiltered summary on all 6 rows: A,A,B,C,C,C -> A=2, B=1, C=3, total=6
    full_summary = build_category_summary(SAMPLE_ROWS)
    print(
        f"Unfiltered rows {SAMPLE_ROWS} -> "
        f"labels={full_summary['labels']}, "
        f"counts={full_summary['counts']}, "
        f"by_category={full_summary['by_category']}, "
        f"total={full_summary['total']}, "
        f"consistent={is_consistent(full_summary)}"
    )

    # 2. Filtered summary for A/B -> A=2, B=1, total=3
    filtered_summary = build_category_summary(SAMPLE_ROWS, selected_categories=SAMPLE_FILTER)
    print(
        f"Filtered to {SAMPLE_FILTER} -> "
        f"labels={filtered_summary['labels']}, "
        f"counts={filtered_summary['counts']}, "
        f"by_category={filtered_summary['by_category']}, "
        f"total={filtered_summary['total']}, "
        f"consistent={is_consistent(filtered_summary)}"
    )
