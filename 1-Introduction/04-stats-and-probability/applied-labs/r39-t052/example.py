"""
R39-T052: Histogram boundary accounting — failure and recovery example
Lesson: 1-Introduction/04-stats-and-probability

This example counts values into explicit half-open bins where the final bin
is right-inclusive.

Given bins [0, 10, 20] and values [0, 9, 10, 20]:
  - Bin [0, 10):  contains 0, 9  → count = 2
  - Bin [10, 20]: contains 10, 20 → count = 2
  (final bin is right-inclusive: 20 is included)

Values outside the range are reported separately as out-of-range.

Focus: Exercise a documented invalid/missing-data case, explain the error,
and demonstrate recovery on the next valid input.

Simplifications:
  - Bins are defined by simple numeric edge lists (no weighted/adaptive bins).
  - Only 1-D histograms; real statistical analysis may need multivariate bins.
  - No density normalization — only raw counts.
"""


class HistogramError(Exception):
    """Raised when histogram input is invalid."""
    pass


def histogram(bin_edges: list, values: list) -> dict:
    """Count values into half-open bins with final bin right-inclusive.

    Parameters
    ----------
    bin_edges : list of numbers
        Sorted ascending, at least two edges (one bin).
    values : list of numbers or None
        Values to bin.  ``None`` entries are treated as missing data.

    Returns
    -------
    dict with keys:
        counts        : list[int] – one count per bin
        out_of_range  : list      – values that fall outside all bins
        missing       : int       – count of None / missing values
        errors        : list[str] – descriptions of any invalid-data issues

    Raises
    ------
    HistogramError
        If bin_edges has fewer than 2 elements or is not sorted ascending.
    """
    # --- validate bin edges ---
    if len(bin_edges) < 2:
        raise HistogramError(
            "Need at least two bin edges to form one bin; "
            f"got {len(bin_edges)}"
        )
    for i in range(1, len(bin_edges)):
        if bin_edges[i] <= bin_edges[i - 1]:
            raise HistogramError(
                f"Bin edges must be strictly ascending; "
                f"edge[{i}]={bin_edges[i]} <= edge[{i-1}]={bin_edges[i-1]}"
            )

    n_bins = len(bin_edges) - 1
    counts = [0] * n_bins
    out_of_range: list = []
    missing = 0
    errors: list[str] = []

    for v in values:
        if v is None:
            missing += 1
            errors.append("Missing value (None) encountered — skipped")
            continue
        if not isinstance(v, (int, float)):
            errors.append(f"Non-numeric value {v!r} — skipped")
            continue

        placed = False
        for i in range(n_bins):
            lo = bin_edges[i]
            hi = bin_edges[i + 1]
            if i < n_bins - 1:
                # Half-open: [lo, hi)
                if lo <= v < hi:
                    counts[i] += 1
                    placed = True
                    break
            else:
                # Final bin: [lo, hi] (right-inclusive)
                if lo <= v <= hi:
                    counts[i] += 1
                    placed = True
                    break
        if not placed:
            out_of_range.append(v)

    return {
        "counts": counts,
        "out_of_range": out_of_range,
        "missing": missing,
        "errors": errors,
    }


def demo() -> None:
    """Run the documented fixture and an error-recovery sequence."""
    print("=== Normal case ===")
    result = histogram([0, 10, 20], [0, 9, 10, 20])
    print(f"  bins [0,10,20], values [0,9,10,20]")
    print(f"  counts:       {result['counts']}")
    print(f"  out_of_range: {result['out_of_range']}")
    print()

    print("=== Out-of-range values ===")
    result = histogram([0, 10, 20], [-5, 0, 10, 25])
    print(f"  bins [0,10,20], values [-5,0,10,25]")
    print(f"  counts:       {result['counts']}")
    print(f"  out_of_range: {result['out_of_range']}")
    print()

    print("=== Invalid/missing data then recovery ===")
    result = histogram([0, 10, 20], [None, 5, None, 15])
    print(f"  bins [0,10,20], values [None,5,None,15]")
    print(f"  counts:       {result['counts']}")
    print(f"  missing:      {result['missing']}")
    print(f"  errors:       {result['errors']}")
    print(f"  (Recovery: valid values 5 and 15 were still counted)")
    print()


if __name__ == "__main__":
    demo()
