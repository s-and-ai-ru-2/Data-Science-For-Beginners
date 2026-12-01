"""Minimal fit/transform missing-value mean imputer with step state trace and invariant checks."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from typing import Iterable, Sequence

DEFAULT_TRAIN: tuple[float | None, ...] = (2, None, 4)
DEFAULT_VALIDATION: tuple[float | None, ...] = (100, None)


def _is_missing(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"Expected numeric value or None, got {type(value).__name__}")
    return math.isnan(float(value))


def _clean_number(value: float) -> int | float:
    return int(value) if float(value).is_integer() else float(value)


@dataclass(frozen=True)
class TraceState:
    step: str
    fitted: bool
    train_mean: float | None
    train_non_missing_count: int
    train_missing_count: int
    imputed_positions: tuple[int, ...] = ()
    output: tuple[int | float, ...] = ()


class LeakageSafeMeanImputer:
    """Fits mean on training observations only and transforms validation without refitting."""

    def __init__(self) -> None:
        self.fitted: bool = False
        self.train_mean: float | None = None
        self.train_non_missing_count: int = 0
        self.train_missing_count: int = 0
        self.trace: list[TraceState] = [
            TraceState(
                step="init",
                fitted=False,
                train_mean=None,
                train_non_missing_count=0,
                train_missing_count=0,
            )
        ]

    def fit(self, train_values: Iterable[int | float | None]) -> "LeakageSafeMeanImputer":
        values = list(train_values)
        if not values:
            raise ValueError("Training observations cannot be empty.")

        observed: list[float] = []
        missing_count = 0
        for item in values:
            if _is_missing(item):
                missing_count += 1
            else:
                observed.append(float(item))  # type: ignore[arg-type]

        if not observed:
            raise ValueError("All-missing training input is rejected; cannot fit mean.")

        self.train_mean = sum(observed) / len(observed)
        self.train_non_missing_count = len(observed)
        self.train_missing_count = missing_count
        self.fitted = True
        self.trace.append(
            TraceState(
                step="fit",
                fitted=True,
                train_mean=self.train_mean,
                train_non_missing_count=self.train_non_missing_count,
                train_missing_count=self.train_missing_count,
            )
        )
        return self

    def transform(self, values: Iterable[int | float | None]) -> list[int | float]:
        if not self.fitted or self.train_mean is None:
            raise RuntimeError("Imputer must be fit on training data before transform.")

        mean_before = self.train_mean
        raw_values = list(values)
        result: list[int | float] = []
        imputed_positions: list[int] = []

        for idx, item in enumerate(raw_values):
            if _is_missing(item):
                result.append(_clean_number(self.train_mean))
                imputed_positions.append(idx)
            else:
                result.append(_clean_number(float(item)))  # type: ignore[arg-type]

        if self.train_mean != mean_before:
            raise AssertionError("Stored training mean mutated during transform.")

        self.trace.append(
            TraceState(
                step="transform_validation",
                fitted=self.fitted,
                train_mean=self.train_mean,
                train_non_missing_count=self.train_non_missing_count,
                train_missing_count=self.train_missing_count,
                imputed_positions=tuple(imputed_positions),
                output=tuple(result),
            )
        )
        return result


def verify_fit_transform_invariant(
    imputer: LeakageSafeMeanImputer,
    validation_inputs: Sequence[int | float | None],
    transformed_output: Sequence[int | float],
) -> None:
    """Verify the invariant linking intermediate fit/transform state to the final output."""
    fit_states = [s for s in imputer.trace if s.step == "fit"]
    transform_states = [s for s in imputer.trace if s.step == "transform_validation"]
    if not fit_states or not transform_states:
        raise AssertionError("Both fit and transform_validation states must be recorded.")

    fit_state = fit_states[-1]
    last_transform = transform_states[-1]

    if not fit_state.fitted or fit_state.train_mean is None:
        raise AssertionError("Fit state must record a fitted non-null train_mean.")
    if fit_state.train_non_missing_count < 1:
        raise AssertionError("Fit state must use at least one non-missing training value.")
    if last_transform.train_mean != fit_state.train_mean:
        raise AssertionError("Validation transform altered stored train_mean (leakage/refit).")
    if len(transformed_output) != len(validation_inputs):
        raise AssertionError("Transformed length must match validation input length.")

    expected_mean = _clean_number(fit_state.train_mean)
    for idx, (raw, out) in enumerate(zip(validation_inputs, transformed_output)):
        if _is_missing(raw):
            if out != expected_mean:
                raise AssertionError(
                    f"Missing index {idx} expected {expected_mean}, got {out}"
                )
        else:
            if out != _clean_number(float(raw)):  # type: ignore[arg-type]
                raise AssertionError(
                    f"Observed index {idx} expected {raw}, got {out}"
                )


def _parse_series_arg(raw: str) -> list[float | None]:
    if not raw.strip():
        return []
    parsed: list[float | None] = []
    for token in raw.split(","):
        cleaned = token.strip()
        if cleaned.lower() in {"none", "null", "nan", ""}:
            parsed.append(None)
        else:
            parsed.append(float(cleaned))
    return parsed


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fit missing-value mean on train only and apply to validation with trace."
    )
    parser.add_argument(
        "--train",
        default="2,None,4",
        help="Comma-separated training observations (default: 2,None,4).",
    )
    parser.add_argument(
        "--validation",
        default="100,None",
        help="Comma-separated validation observations (default: 100,None).",
    )
    args = parser.parse_args(argv)

    train_vals = _parse_series_arg(args.train)
    val_vals = _parse_series_arg(args.validation)

    imputer = LeakageSafeMeanImputer().fit(train_vals)
    transformed = imputer.transform(val_vals)
    verify_fit_transform_invariant(imputer, val_vals, transformed)

    payload = {
        "train_mean": _clean_number(imputer.train_mean),  # type: ignore[arg-type]
        "validation_output": transformed,
        "trace": [asdict(state) for state in imputer.trace],
    }
    print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
