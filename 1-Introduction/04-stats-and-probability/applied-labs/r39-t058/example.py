"""Histogram boundary accounting experiment using Python standard library only.

SIMULATION / MOCK NOTE:
This module runs a small local experiment on synthetic number lists. It does
not load real-world datasets, train models, or make claims about real-world
model accuracy, hardware speed, or cloud behavior.
"""

import math


def validate_edges(edges):
    """Check that bin edges form at least one valid, strictly increasing interval."""
    # We need at least 2 edges to form 1 bin: [edges[0], edges[1]].
    if len(edges) < 2:
        raise ValueError("At least 2 bin edges are required to define 1 bin.")

    # Reject NaN edges because NaN breaks order comparisons.
    for edge in edges:
        if math.isnan(edge):
            raise ValueError("Bin edges cannot be NaN.")

    # Every next edge must be strictly larger than the previous edge.
    for index in range(len(edges) - 1):
        if edges[index] >= edges[index + 1]:
            raise ValueError(
                "Bin edges must be strictly increasing (no duplicates or unsorted edges)."
            )


def count_histogram_bins(values, edges):
    """Count values into half-open bins [a, b), with the final bin [a, b] right-inclusive.

    Values smaller than edges[0] or larger than edges[-1] are reported separately
    instead of being forced into the first or last bin.
    """
    validate_edges(edges)

    # Create one counter per bin. N edges produce N - 1 bins.
    num_bins = len(edges) - 1
    counts = [0] * num_bins
    below = []
    above = []
    comparisons = 0

    first_edge = edges[0]
    last_edge = edges[-1]

    for value in values:
        if math.isnan(value):
            raise ValueError("Input values cannot be NaN.")

        # Step 1: Check if the value falls below the first bin edge.
        comparisons += 1
        if value < first_edge:
            below.append(value)
            continue

        # Step 2: Check if the value falls above the final bin edge.
        comparisons += 1
        if value > last_edge:
            above.append(value)
            continue

        # Step 3: Value is inside [first_edge, last_edge].
        # Check every non-final bin using half-open rule: value < upper_edge.
        placed = False
        for bin_index in range(num_bins - 1):
            comparisons += 1
            if value < edges[bin_index + 1]:
                counts[bin_index] += 1
                placed = True
                break

        # If no earlier bin matched, it belongs to the final right-inclusive bin [a, b].
        if not placed:
            counts[-1] += 1

    outside_count = len(below) + len(above)
    total_values = len(values)

    # Consistency check: every input value must be counted in either a bin or outside.
    accounting_ok = (sum(counts) + outside_count) == total_values
    if not accounting_ok:
        raise AssertionError(
            "Accounting mismatch: bin counts plus outside values must equal total inputs."
        )

    return {
        "edges": list(edges),
        "counts": counts,
        "below": below,
        "above": above,
        "outside_count": outside_count,
        "total_values": total_values,
        "comparisons": comparisons,
        "accounting_ok": accounting_ok,
    }


def run_three_config_comparison():
    """Compare 3 controlled bin layouts on the same fixed input fixture.

    Metric 1 (Correctness): exact match against hand-written expected counts.
    Metric 2 (Cost): deterministic count of boundary comparisons (not wall-clock time).
    """
    sample_values = [0, 3, 9, 10, 14, 20, -2, 25]

    configs = [
        {
            "name": "Coarse (2 bins)",
            "edges": [0, 10, 20],
            "expected_counts": [3, 3],
            "expected_below": [-2],
            "expected_above": [25],
        },
        {
            "name": "Medium (4 bins)",
            "edges": [0, 5, 10, 15, 20],
            "expected_counts": [2, 1, 2, 1],
            "expected_below": [-2],
            "expected_above": [25],
        },
        {
            "name": "Fine (10 bins)",
            "edges": [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20],
            "expected_counts": [1, 1, 0, 0, 1, 1, 0, 1, 0, 1],
            "expected_below": [-2],
            "expected_above": [25],
        },
    ]

    results = []
    for cfg in configs:
        output = count_histogram_bins(sample_values, cfg["edges"])
        correct = (
            output["counts"] == cfg["expected_counts"]
            and output["below"] == cfg["expected_below"]
            and output["above"] == cfg["expected_above"]
            and output["accounting_ok"]
        )
        results.append(
            {
                "name": cfg["name"],
                "num_bins": len(cfg["edges"]) - 1,
                "edges": cfg["edges"],
                "counts": output["counts"],
                "expected_counts": cfg["expected_counts"],
                "outside_count": output["outside_count"],
                "comparisons": output["comparisons"],
                "correct": correct,
            }
        )

    return {
        "sample_values": sample_values,
        "results": results,
        "trade_off_note": (
            "More bins give finer detail across [0, 20], but linear bin scanning "
            "requires more boundary comparisons per in-range value. All three "
            "configs pass exact boundary accounting; this synthetic check says "
            "nothing about real-world model accuracy."
        ),
    }


def main():
    """Print the worked example, an outside-values example, and the 3-config comparison."""
    print("=== SIMULATION / MOCK: Histogram Boundary Accounting ===")

    # 1. Exact worked fixture from the task specification.
    worked = count_histogram_bins([0, 9, 10, 20], [0, 10, 20])
    print("\n1) Worked Example (no outside values):")
    print(f"   Edges:        {worked['edges']}")
    print("   Values:       [0, 9, 10, 20]")
    print(f"   Bin counts:   {worked['counts']}")
    print(f"   Below range:  {worked['below']}")
    print(f"   Above range:  {worked['above']}")
    print(f"   Accounting OK: {worked['accounting_ok']}")

    # 2. Example showing outside values reported separately.
    outside_demo = count_histogram_bins([-1, 0, 9, 10, 20, 21], [0, 10, 20])
    print("\n2) Outside-Range Example:")
    print(f"   Edges:        {outside_demo['edges']}")
    print("   Values:       [-1, 0, 9, 10, 20, 21]")
    print(f"   Bin counts:   {outside_demo['counts']}")
    print(f"   Below range:  {outside_demo['below']}")
    print(f"   Above range:  {outside_demo['above']}")
    print(f"   Accounting OK: {outside_demo['accounting_ok']}")

    # 3. Three-configuration comparison.
    comparison = run_three_config_comparison()
    print("\n3) Three-Configuration Comparison (fixed values = "
          f"{comparison['sample_values']}):")
    for row in comparison["results"]:
        print(
            f"   - {row['name']}: counts={row['counts']}, "
            f"outside={row['outside_count']}, "
            f"comparisons={row['comparisons']}, correct={row['correct']}"
        )
    print(f"   Trade-off: {comparison['trade_off_note']}")


if __name__ == "__main__":
    main()
