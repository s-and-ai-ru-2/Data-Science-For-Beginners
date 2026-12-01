"""Minimal local category summary example for Lesson 12 (Visualizing Relationships)."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Sequence

DEFAULT_ROWS: tuple[str, ...] = ("A", "A", "B", "C", "C", "C")


@dataclass(frozen=True)
class CategorySummary:
    """Aligned category labels, counts, and aggregate total for one filtered view."""

    labels: tuple[str, ...]
    counts: tuple[int, ...]
    total: int

    def format_line(self) -> str:
        pairs = [f"{label}={count}" for label, count in zip(self.labels, self.counts)]
        pairs.append(f"total={self.total}")
        return ",".join(pairs)


def _validate_labels(items: Iterable[str], field_name: str) -> list[str]:
    validated: list[str] = []
    for item in items:
        if not isinstance(item, str):
            raise TypeError(f"{field_name} entries must be str, got {type(item).__name__}")
        if not item.strip():
            raise ValueError(f"{field_name} entries must be non-empty non-whitespace strings")
        validated.append(item)
    return validated


def verify_summary_alignment(
    labels: Sequence[str],
    counts: Sequence[int],
    total: int,
) -> None:
    """Verify that labels, counts, and displayed total are consistent and non-negative."""
    if len(labels) != len(counts):
        raise ValueError("labels and counts must have identical lengths")
    if len(set(labels)) != len(labels):
        raise ValueError("labels must be unique")
    if any(not isinstance(c, int) or isinstance(c, bool) or c < 0 for c in counts):
        raise ValueError("counts must be non-negative integers")
    if sum(counts) != total:
        raise ValueError(f"total ({total}) does not match sum of counts ({sum(counts)})")


def summarize_categories(
    rows: Iterable[str] = DEFAULT_ROWS,
    allowed_categories: Iterable[str] | None = None,
) -> CategorySummary:
    """Group `rows` by category label, optionally filter, and verify total alignment.

    Boundary decision:
    - Smallest valid input: 1 non-empty category string (e.g. ["A"] -> A=1,total=1).
    - Boundary input: empty `rows` ([]) or a filter matching zero rows returns a valid
      zero-total summary (labels=(), counts=(), total=0) so empty chart slices stay consistent.
    - Invalid input: non-string or blank/whitespace labels raise TypeError / ValueError.
    """
    clean_rows = _validate_labels(rows, "rows")
    if allowed_categories is not None:
        allowed_set = set(_validate_labels(allowed_categories, "allowed_categories"))
        filtered = [r for r in clean_rows if r in allowed_set]
    else:
        filtered = clean_rows

    counts_map = Counter(filtered)
    labels = tuple(sorted(counts_map.keys()))
    counts = tuple(counts_map[label] for label in labels)
    total = len(filtered)

    verify_summary_alignment(labels, counts, total)
    return CategorySummary(labels=labels, counts=counts, total=total)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Summarize category rows and verify label/count/total alignment."
    )
    parser.add_argument(
        "--rows",
        default=",".join(DEFAULT_ROWS),
        help="Comma-separated category rows (default: A,A,B,C,C,C).",
    )
    parser.add_argument(
        "--filter",
        default=None,
        help="Optional comma-separated categories to include (e.g. A,B).",
    )
    args = parser.parse_args(argv)

    rows = [item for item in args.rows.split(",")] if args.rows != "" else []
    allowed = [item for item in args.filter.split(",")] if args.filter is not None and args.filter != "" else (
        [] if args.filter == "" else None
    )

    summary = summarize_categories(rows, allowed)
    print(summary.format_line())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
