"""Applied lab R39-T042: Fit-only-on-train missing-value mean imputer.

Demonstrates strict fit/transform separation to avoid data leakage when filling
missing values (``None``):

- ``fit(train)`` computes and stores the arithmetic mean from non-missing
  training observations only, rejecting empty or all-missing training input.
- ``transform(values)`` fills ``None`` entries using the stored training mean
  without refitting on validation observations.

Example:
    Training ``[2, None, 4]`` yields mean ``3.0``; validation ``[100, None]``
    becomes ``[100.0, 3.0]``, not ``[100.0, 100.0]``.

Simulation / scope notice:
    Uses tiny in-memory Python fixtures and pure standard library (no Pandas
    DataFrame, external CSV dataset, or ML model training).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any, Dict, List, Optional, Sequence

BOUNDARY_DECISIONS: Dict[str, str] = {
    "smallest_valid_train": (
        "observed_count == 1 (e.g. [5] or [None, 5]) is accepted because the "
        "arithmetic mean sum/n is well-defined for n >= 1."
    ),
    "invalid_train_boundary": (
        "observed_count == 0 (e.g. [] or [None] or [None, None]) is rejected "
        "with ValueError because no finite training mean exists (0/0)."
    ),
    "valid_all_missing_and_empty_validation": (
        "An all-missing ([None, None]) or empty ([]) validation input is valid "
        "during transform() because transform never refits and reuses the stored "
        "training mean."
    ),
    "no_leakage_invariant": (
        "Calling transform([100, None]) after fitting [2, None, 4] must leave "
        "mean_ == 3.0 unchanged and produce [100.0, 3.0] rather than [100.0, 100.0]."
    ),
}


class NotFittedError(RuntimeError):
    """Raised when transform() is called before fit()."""


def _validate_sequence(items: Any, *, label: str) -> List[Any]:
    if isinstance(items, (str, bytes, bytearray)):
        raise TypeError(f"{label} must be a sequence of numbers or None, not {type(items).__name__}.")
    try:
        return list(items)
    except TypeError as exc:
        raise TypeError(f"{label} must be an iterable of numbers or None.") from exc


def _validate_optional_number(value: Any, *, label: str) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must be int, float, or None, got {type(value).__name__}.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{label} must be finite when present, got {value!r}.")
    return numeric


class TrainMeanImputer:
    """Imputes missing (None) values using the mean fitted on training data only."""

    def __init__(self) -> None:
        self.mean_: Optional[float] = None
        self.observed_count_: int = 0
        self.missing_count_: int = 0
        self.fit_calls_: int = 0

    def fit(self, train_values: Sequence[Optional[float]]) -> "TrainMeanImputer":
        """Fit the mean on non-missing training observations only."""
        raw = _validate_sequence(train_values, label="train_values")
        observed: List[float] = []
        missing = 0
        for idx, item in enumerate(raw):
            val = _validate_optional_number(item, label=f"train_values[{idx}]")
            if val is None:
                missing += 1
            else:
                observed.append(val)

        if not observed:
            raise ValueError(
                "Cannot fit mean: training input contains no non-missing observations."
            )

        self.mean_ = sum(observed) / len(observed)
        self.observed_count_ = len(observed)
        self.missing_count_ = missing
        self.fit_calls_ += 1
        return self

    def transform(self, values: Sequence[Optional[float]]) -> List[float]:
        """Fill missing values using the stored training mean without refitting."""
        if self.mean_ is None:
            raise NotFittedError("TrainMeanImputer must be fitted on training data before transform().")

        raw = _validate_sequence(values, label="values")
        transformed: List[float] = []
        for idx, item in enumerate(raw):
            val = _validate_optional_number(item, label=f"values[{idx}]")
            transformed.append(self.mean_ if val is None else val)
        return transformed

    def fit_transform(self, train_values: Sequence[Optional[float]]) -> List[float]:
        """Fit on training values and return transformed training values."""
        return self.fit(train_values).transform(train_values)


def run_fixture_suite() -> Dict[str, Any]:
    """Run the canonical, smallest valid, boundary, and invalid fixture cases."""
    canonical_imputer = TrainMeanImputer().fit([2, None, 4])
    canonical_val = canonical_imputer.transform([100, None])

    smallest_imputer = TrainMeanImputer().fit([5])
    smallest_val = smallest_imputer.transform([None])

    all_missing_val = canonical_imputer.transform([None, None])
    empty_val = canonical_imputer.transform([])

    invalid_results: List[Dict[str, Any]] = []
    for name, bad_train in (
        ("single_none_train", [None]),
        ("all_none_train", [None, None]),
        ("empty_train", []),
    ):
        try:
            TrainMeanImputer().fit(bad_train)
            rejected = False
            error_msg = ""
        except ValueError as exc:
            rejected = True
            error_msg = str(exc)
        invalid_results.append(
            {
                "case": name,
                "train": bad_train,
                "rejected": rejected,
                "error": error_msg,
            }
        )

    return {
        "mode": "deterministic_local_fixture (pure Python stdlib, no Pandas/CSV/cloud service)",
        "cases": {
            "canonical_no_leakage": {
                "train": [2, None, 4],
                "validation": [100, None],
                "fitted_mean": canonical_imputer.mean_,
                "transformed_validation": canonical_val,
                "leaky_refit_counterexample": [100.0, 100.0],
            },
            "smallest_valid_train": {
                "train": [5],
                "validation": [None],
                "fitted_mean": smallest_imputer.mean_,
                "transformed_validation": smallest_val,
            },
            "boundary_all_missing_validation": {
                "train": [2, None, 4],
                "validation": [None, None],
                "fitted_mean": canonical_imputer.mean_,
                "transformed_validation": all_missing_val,
            },
            "boundary_empty_validation": {
                "train": [2, None, 4],
                "validation": [],
                "fitted_mean": canonical_imputer.mean_,
                "transformed_validation": empty_val,
            },
            "invalid_training_cases": invalid_results,
        },
        "boundary_decisions": dict(BOUNDARY_DECISIONS),
    }


def _parse_optional_number_list(raw: str) -> List[Optional[float]]:
    stripped = raw.strip()
    if not stripped:
        return []
    items: List[Optional[float]] = []
    for token in stripped.split(","):
        text = token.strip()
        if text.lower() in ("none", "null", ""):
            items.append(None)
        else:
            try:
                items.append(float(text))
            except ValueError as exc:
                raise ValueError(f"Invalid numeric/None token: {text!r}") from exc
    return items


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for running the R39-T042 fit/transform imputer lab."""
    parser = argparse.ArgumentParser(
        description="Fit missing-value mean on training data only and transform validation data."
    )
    parser.add_argument(
        "--train",
        default=None,
        help="Comma-separated training values using 'None' for missing (e.g. 2,None,4).",
    )
    parser.add_argument(
        "--validation",
        default=None,
        help="Comma-separated validation values using 'None' for missing (e.g. 100,None).",
    )
    parser.add_argument(
        "--expected-mean",
        type=float,
        default=None,
        help="Optional expected fitted training mean; exits non-zero on mismatch.",
    )
    parser.add_argument(
        "--expected-validation",
        default=None,
        help="Optional comma-separated expected validation output; exits non-zero on mismatch.",
    )

    args = parser.parse_args(argv)
    try:
        if args.train is not None:
            train_vals = _parse_optional_number_list(args.train)
            val_vals = (
                _parse_optional_number_list(args.validation)
                if args.validation is not None
                else []
            )
            imputer = TrainMeanImputer().fit(train_vals)
            transformed = imputer.transform(val_vals)

            if args.expected_mean is not None and imputer.mean_ != args.expected_mean:
                print(
                    f"Assertion failed: expected mean {args.expected_mean}, got {imputer.mean_}",
                    file=sys.stderr,
                )
                return 1
            if args.expected_validation is not None:
                expected_val = [
                    float(tok.strip())
                    for tok in args.expected_validation.split(",")
                    if tok.strip()
                ]
                if transformed != expected_val:
                    print(
                        f"Assertion failed: expected validation {expected_val}, got {transformed}",
                        file=sys.stderr,
                    )
                    return 1

            print(
                json.dumps(
                    {
                        "mode": "deterministic_local_fixture (single CLI run)",
                        "train": train_vals,
                        "validation": val_vals,
                        "fitted_mean": imputer.mean_,
                        "transformed_validation": transformed,
                    },
                    indent=2,
                )
            )
            return 0

        print(json.dumps(run_fixture_suite(), indent=2))
        return 0
    except (NotFittedError, TypeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
