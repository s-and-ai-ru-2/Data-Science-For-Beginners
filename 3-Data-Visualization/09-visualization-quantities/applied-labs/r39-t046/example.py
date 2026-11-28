"""Category summary: labels, counts and total built from the same rows."""


def summarize_baseline(rows, include=None) -> dict:
    """Return labels, counts and total in one straightforward function.

    rows is a sequence of category names. include, if given, is a collection
    of the categories to keep. A non-string label raises ValueError.
    """
    if isinstance(include, str):
        raise ValueError("include must be a collection of labels, not a string")
    keep = None if include is None else set(include)
    tally = {}
    for label in rows:
        if not isinstance(label, str):
            raise ValueError(f"category label must be a string, got {label!r}")
        if keep is None or label in keep:
            tally[label] = tally.get(label, 0) + 1
    labels = sorted(tally)
    counts = [tally[label] for label in labels]
    return {"labels": labels, "counts": counts, "total": sum(counts)}


def count_categories(rows, include=None) -> dict:
    """Return a {label: count} dict for the rows that pass the filter."""
    if isinstance(include, str):
        raise ValueError("include must be a collection of labels, not a string")
    keep = None if include is None else set(include)
    tally = {}
    for label in rows:
        if not isinstance(label, str):
            raise ValueError(f"category label must be a string, got {label!r}")
        if keep is None or label in keep:
            tally[label] = tally.get(label, 0) + 1
    return tally


def summarize(rows, include=None) -> dict:
    """Same contract as summarize_baseline, with counting extracted."""
    tally = count_categories(rows, include)
    labels = sorted(tally)
    counts = [tally[label] for label in labels]
    return {"labels": labels, "counts": counts, "total": sum(counts)}


def check_consistency(summary: dict) -> bool:
    """Return True if labels and counts line up and counts add up to total.

    This cannot detect two counts that were swapped between labels.
    """
    return (
        len(summary["labels"]) == len(summary["counts"])
        and sum(summary["counts"]) == summary["total"]
    )


if __name__ == "__main__":
    fixture = ["A", "A", "B", "C", "C", "C"]
    print("All rows:", summarize(fixture))
    print("A and B only:", summarize(fixture, include=["A", "B"]))
