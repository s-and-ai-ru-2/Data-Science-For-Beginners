"""Applied lab R39-T045: Explicit half-open histogram binning with a local adapter.

This module illustrates the bin-edge and inclusion semantics underlying
histogram distributions in ``3-Data-Visualization/10-visualization-distributions``:
every bin except the last is half-open ``[left, right)``, the final bin is
right-inclusive ``[left, right]``, and values outside ``[bins[0], bins[-1]]``
are reported separately so total counts remain transparent.

External dependencies (data ingestion and external histogram/plotting services)
are placed behind callable interfaces (``DataFeed`` and ``DistributionBackend``)
with deterministic local adapters for offline, zero-dependency execution.
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
import json
import math
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence

DataFeed = Callable[[], Sequence[float]]
DistributionBackend = Callable[[Sequence[float], Sequence[float]], Dict[str, Any]]

DEFAULT_BINS: List[float] = [0, 10, 20]
DEFAULT_VALUES: List[float] = [0, 9, 10, 20]

UNVERIFIED_REAL_SERVICE_BEHAVIORS: List[str] = [
    "Network transport, authentication, rate limits, timeouts, and partial responses from a remote data or analytics service.",
    "Real CSV/DataFrame ingestion edge cases from data/birds.csv such as NaN/missing values, malformed rows, or dtype coercion.",
    "Matplotlib/Seaborn visual rendering, patch geometry, figure layout, 2D histograms, and KDE bandwidth smoothing (bw_adjust).",
    "Cloud service scaling, distributed dataset partitioning, or real hardware/GPU performance.",
]


def _validate_finite_number(value: Any, *, label: str) -> float:
    """Validate that a single input is a finite int or float (excluding bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must contain real numbers (int or float), got {type(value).__name__}.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{label} must contain finite numbers, got {value!r}.")
    return numeric


def _validate_sequence(items: Any, *, label: str) -> List[Any]:
    """Ensure input is an iterable sequence other than str/bytes."""
    if isinstance(items, (str, bytes, bytearray)):
        raise TypeError(f"{label} must be a sequence of numbers, not {type(items).__name__}.")
    try:
        return list(items)
    except TypeError as exc:
        raise TypeError(f"{label} must be an iterable of numbers.") from exc


def count_values_in_bins(values: Sequence[float], bins: Sequence[float]) -> Dict[str, Any]:
    """Count values in explicit half-open bins, making the final bin right-inclusive.

    Args:
        values: Numeric observations to classify.
        bins: Strictly increasing bin edges with at least two edges.

    Returns:
        A dictionary containing the normalized ``bins``, human-readable
        ``intervals``, per-bin ``counts``, ``in_range_count``,
        ``outside_range``, ``outside_count``, ``below_range``, ``above_range``,
        and ``total_count``.

    Raises:
        TypeError: If ``values`` or ``bins`` is not a numeric sequence or
            contains non-numeric items (including booleans).
        ValueError: If ``bins`` has fewer than two edges, is not strictly
            increasing, or if any edge or value is non-finite.
    """
    raw_bins = _validate_sequence(bins, label="bins")
    if len(raw_bins) < 2:
        raise ValueError("bins must contain at least two edges to define one bin.")

    validated_bins: List[float] = []
    for idx, edge in enumerate(raw_bins):
        numeric_edge = _validate_finite_number(edge, label=f"bins[{idx}]")
        if validated_bins and numeric_edge <= validated_bins[-1]:
            raise ValueError(
                f"bins must be strictly increasing; got {numeric_edge!r} after {validated_bins[-1]!r}."
            )
        validated_bins.append(numeric_edge)

    raw_values = _validate_sequence(values, label="values")
    validated_values: List[float] = [
        _validate_finite_number(val, label=f"values[{idx}]")
        for idx, val in enumerate(raw_values)
    ]

    num_bins = len(validated_bins) - 1
    counts = [0] * num_bins
    below_range: List[float] = []
    above_range: List[float] = []
    outside_range: List[float] = []

    low_edge = validated_bins[0]
    high_edge = validated_bins[-1]

    for val in validated_values:
        if val < low_edge:
            below_range.append(val)
            outside_range.append(val)
        elif val > high_edge:
            above_range.append(val)
            outside_range.append(val)
        elif val == high_edge:
            # Final bin is right-inclusive: [bins[-2], bins[-1]]
            counts[num_bins - 1] += 1
        else:
            # All bins except the last are half-open: [bins[i], bins[i+1])
            bin_index = bisect_right(validated_bins, val) - 1
            counts[bin_index] += 1

    intervals: List[str] = []
    for idx in range(num_bins):
        left = raw_bins[idx]
        right = raw_bins[idx + 1]
        closing = "]" if idx == num_bins - 1 else ")"
        intervals.append(f"[{left}, {right}{closing}")

    return {
        "bins": raw_bins,
        "intervals": intervals,
        "counts": counts,
        "in_range_count": sum(counts),
        "outside_range": outside_range,
        "outside_count": len(outside_range),
        "below_range": below_range,
        "above_range": above_range,
        "total_count": len(validated_values),
    }


def make_local_fixture_feed(values: Sequence[float] = DEFAULT_VALUES) -> DataFeed:
    """Return a deterministic local DataFeed callable backed by an in-memory fixture."""
    snapshot = list(values)

    def _local_feed() -> List[float]:
        return list(snapshot)

    return _local_feed


def local_histogram_adapter(values: Sequence[float], bins: Sequence[float]) -> Dict[str, Any]:
    """Deterministic local DistributionBackend adapter (no external plotting/cloud service)."""
    return count_values_in_bins(values, bins)


def run_distribution_check(
    bins: Sequence[float] = DEFAULT_BINS,
    *,
    data_feed: Optional[DataFeed] = None,
    backend: Optional[DistributionBackend] = None,
) -> Dict[str, Any]:
    """Execute the distribution check through callable feed and backend interfaces."""
    resolved_feed = make_local_fixture_feed(DEFAULT_VALUES) if data_feed is None else data_feed
    resolved_backend = local_histogram_adapter if backend is None else backend

    if not callable(resolved_feed):
        raise TypeError("data_feed must be callable.")
    if not callable(resolved_backend):
        raise TypeError("backend must be callable.")

    values = list(resolved_feed())
    backend_result = resolved_backend(values, bins)

    return {
        "mode": "deterministic_local_adapter (mock/simulation for external data and plotting backend)",
        "values": values,
        "bins": backend_result["bins"],
        "intervals": backend_result["intervals"],
        "counts": backend_result["counts"],
        "in_range_count": backend_result["in_range_count"],
        "outside_range": backend_result["outside_range"],
        "outside_count": backend_result["outside_count"],
        "below_range": backend_result["below_range"],
        "above_range": backend_result["above_range"],
        "total_count": backend_result["total_count"],
        "unverified_real_service_behaviors": list(UNVERIFIED_REAL_SERVICE_BEHAVIORS),
    }


def _parse_number_list(raw: str) -> List[float]:
    """Parse a comma-separated list of numbers (int when lossless, else float)."""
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
    """Parse a comma-separated list of integers."""
    stripped = raw.strip()
    if not stripped:
        return []
    return [int(token.strip()) for token in stripped.split(",")]


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for running the distribution lab in a fresh process."""
    parser = argparse.ArgumentParser(
        description="Count values in explicit half-open bins (final bin right-inclusive)."
    )
    parser.add_argument(
        "--bins",
        default="0,10,20",
        help="Comma-separated strictly increasing bin edges (default: 0,10,20).",
    )
    parser.add_argument(
        "--values",
        default="0,9,10,20",
        help="Comma-separated numeric values (default: 0,9,10,20).",
    )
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
        output = run_distribution_check(bins, data_feed=make_local_fixture_feed(values))

        if args.expected_counts is not None:
            expected_counts = _parse_int_list(args.expected_counts)
            if output["counts"] != expected_counts:
                print(
                    f"Assertion failed: expected counts {expected_counts}, got {output['counts']}",
                    file=sys.stderr,
                )
                return 1

        if args.expected_outside is not None:
            expected_outside = _parse_number_list(args.expected_outside)
            if output["outside_range"] != expected_outside:
                print(
                    f"Assertion failed: expected outside_range {expected_outside}, got {output['outside_range']}",
                    file=sys.stderr,
                )
                return 1

        print(json.dumps(output, indent=2))
        return 0
    except (TypeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
