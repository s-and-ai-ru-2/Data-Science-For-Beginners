"""Applied lab R39-T041: Minimal explicit half-open bin counter for Statistics & Probability.

Connects histogram binning to ``1-Introduction/04-stats-and-probability/README.md``:
every interval except the last is half-open ``[t_1, t_2)`` (matching
``P(t_1 <= X < t_2)``), the final bin is right-inclusive ``[t_{k-1}, t_k]``,
and observations outside ``[bins[0], bins[-1]]`` are reported separately so the
total sample count ``n`` is preserved.

Simulation / scope notice:
    Runs locally on small in-memory numeric fixtures using Python's standard
    library only. Does not load external datasets, render plots, or compute
    continuous probability density integrals or t-tests.
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
import json
import math
import sys
from typing import Any, Dict, List, Optional, Sequence

DEFAULT_BINS: List[float] = [0, 10, 20]
DEFAULT_VALUES: List[float] = [0, 9, 10, 20]

LESSON_CONCEPT_MAPPING: Dict[str, str] = {
    "input.values": "Sample observations x_1..x_n of random variable X (Real-world Data).",
    "input.bins": "Ordered bin edges [b_0..b_k] defining half-open intervals [b_i, b_{i+1}) and closed final bin [b_{k-1}, b_k] (Probability Distribution / Histogram bins).",
    "output.intervals": "Explicit interval labels showing P(t_1 <= X < t_2) half-open bounds and right-inclusive final bin.",
    "output.counts": "Frequency of sample observations falling in each bin (histogram bar heights).",
    "output.in_range_count": "Total observations inside [bins[0], bins[-1]].",
    "output.outside_range": "Observations outside [bins[0], bins[-1]] reported separately (analogous to out-of-range extreme values).",
    "output.total_count": "Total sample size n = in_range_count + outside_count.",
}


def _validate_finite_number(value: Any, *, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must contain real numbers (int or float), got {type(value).__name__}.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{label} must contain finite numbers, got {value!r}.")
    return numeric


def _validate_sequence(items: Any, *, label: str) -> List[Any]:
    if isinstance(items, (str, bytes, bytearray)):
        raise TypeError(f"{label} must be a sequence of numbers, not {type(items).__name__}.")
    try:
        return list(items)
    except TypeError as exc:
        raise TypeError(f"{label} must be an iterable of numbers.") from exc


def count_in_bins(
    values: Sequence[float] = DEFAULT_VALUES,
    bins: Sequence[float] = DEFAULT_BINS,
) -> Dict[str, Any]:
    """Count sample observations in explicit half-open bins (final bin right-inclusive)."""
    raw_bins = _validate_sequence(bins, label="bins")
    if len(raw_bins) < 2:
        raise ValueError("bins must contain at least two edges.")

    numeric_bins: List[float] = []
    for idx, edge in enumerate(raw_bins):
        num_edge = _validate_finite_number(edge, label=f"bins[{idx}]")
        if numeric_bins and num_edge <= numeric_bins[-1]:
            raise ValueError(
                f"bins must be strictly increasing; got {num_edge!r} after {numeric_bins[-1]!r}."
            )
        numeric_bins.append(num_edge)

    raw_values = _validate_sequence(values, label="values")
    numeric_values = [
        _validate_finite_number(val, label=f"values[{idx}]")
        for idx, val in enumerate(raw_values)
    ]

    num_bins = len(numeric_bins) - 1
    counts = [0] * num_bins
    below_range: List[float] = []
    above_range: List[float] = []
    outside_range: List[float] = []

    low_edge = numeric_bins[0]
    high_edge = numeric_bins[-1]

    for val in numeric_values:
        if val < low_edge:
            below_range.append(val)
            outside_range.append(val)
        elif val > high_edge:
            above_range.append(val)
            outside_range.append(val)
        elif val == high_edge:
            counts[num_bins - 1] += 1
        else:
            bin_idx = bisect_right(numeric_bins, val) - 1
            counts[bin_idx] += 1

    intervals = [
        f"[{raw_bins[i]}, {raw_bins[i + 1]}{']' if i == num_bins - 1 else ')'}"
        for i in range(num_bins)
    ]

    return {
        "mode": "local_in_memory_fixture (pure Python stdlib, no external dataset/plotting)",
        "values": raw_values,
        "bins": raw_bins,
        "intervals": intervals,
        "counts": counts,
        "in_range_count": sum(counts),
        "outside_range": outside_range,
        "outside_count": len(outside_range),
        "below_range": below_range,
        "above_range": above_range,
        "total_count": len(numeric_values),
        "concept_mapping": dict(LESSON_CONCEPT_MAPPING),
    }


def _parse_number_list(raw: str) -> List[float]:
    stripped = raw.strip()
    if not stripped:
        return []
    parsed: List[float] = []
    for token in stripped.split(","):
        text = token.strip()
        try:
            num = float(text)
        except ValueError as exc:
            raise ValueError(f"Invalid numeric token: {text!r}") from exc
        if math.isfinite(num) and num.is_integer() and "." not in text and "e" not in text.lower():
            parsed.append(int(text))
        else:
            parsed.append(num)
    return parsed


def _parse_int_list(raw: str) -> List[int]:
    stripped = raw.strip()
    if not stripped:
        return []
    return [int(tok.strip()) for tok in stripped.split(",")]


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for running the R39-T041 minimal bin-counting example."""
    parser = argparse.ArgumentParser(
        description="Count values in explicit half-open bins (final bin right-inclusive)."
    )
    parser.add_argument("--bins", default="0,10,20", help="Comma-separated strictly increasing bin edges.")
    parser.add_argument("--values", default="0,9,10,20", help="Comma-separated numeric values.")
    parser.add_argument(
        "--expected-counts",
        default=None,
        help="Optional comma-separated expected bin counts; exits non-zero on mismatch.",
    )
    parser.add_argument(
        "--expected-outside",
        default=None,
        help="Optional comma-separated expected out-of-range values; exits non-zero on mismatch.",
    )

    args = parser.parse_args(argv)
    try:
        bins = _parse_number_list(args.bins)
        values = _parse_number_list(args.values)
        result = count_in_bins(values, bins)

        if args.expected_counts is not None:
            expected_counts = _parse_int_list(args.expected_counts)
            if result["counts"] != expected_counts:
                print(
                    f"Assertion failed: expected counts {expected_counts}, got {result['counts']}",
                    file=sys.stderr,
                )
                return 1

        if args.expected_outside is not None:
            expected_outside = _parse_number_list(args.expected_outside)
            if result["outside_range"] != expected_outside:
                print(
                    f"Assertion failed: expected outside_range {expected_outside}, got {result['outside_range']}",
                    file=sys.stderr,
                )
                return 1

        print(json.dumps(result, indent=2))
        return 0
    except (TypeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
