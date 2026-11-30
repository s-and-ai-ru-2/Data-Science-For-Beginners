"""Applied lab R39-T043: Client-side model sampling consent state machine.

Models a server request for client-side model sampling as a local deterministic
state machine with ``pending``, ``approved``, and ``denied`` outcomes:

- Denied consent never calls the model stub (``model_calls == 0``).
- Approved consent calls the model stub exactly once (``model_calls == 1``).
- A completed request (``approved`` or ``denied``) cannot be decided/approved
  again (raises ``DuplicateDecisionError``).

Contribution focus:
    Compares the stateful direct implementation (``ClientSamplingRequest``)
    against an explicit expected-result table and stateless independent
    reference calculation using identical decision sequences.

Simulation / mock notice:
    All model sampling is performed by a deterministic local stub callable
    (``local_model_stub``) over small in-memory fixtures. No real model
    weights, network transport, client device, or cloud API is used.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

ModelStub = Callable[[str, int], List[Dict[str, Any]]]

VALID_STATES: Tuple[str, ...] = ("pending", "approved", "denied")
VALID_DECISIONS: Tuple[str, ...] = ("approve", "deny")

UNVERIFIED_REAL_BEHAVIORS: List[str] = [
    "No real client-server HTTP/RPC network transport, TLS, or cryptographic consent signing.",
    "No persistent storage, distributed locking, or concurrent multi-request race-condition handling.",
    "No Pandas DataFrame sampling on the Kaggle email-spam dataset or real trained ML model inference.",
]


class DuplicateDecisionError(ValueError):
    """Raised when a decision is attempted on an already-completed request."""


def local_model_stub(request_id: str, sample_size: int) -> List[Dict[str, Any]]:
    """Deterministic local mock representing a client-side model sampler."""
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be a non-empty string.")
    if isinstance(sample_size, bool) or not isinstance(sample_size, int) or sample_size < 1:
        raise ValueError("sample_size must be a positive integer.")
    return [
        {
            "request_id": request_id,
            "sample_index": idx,
            "predicted_label": "spam" if idx % 2 == 1 else "ham",
            "mock": True,
        }
        for idx in range(sample_size)
    ]


class ClientSamplingRequest:
    """Local state machine for a server request requiring client sampling consent."""

    def __init__(
        self,
        request_id: str,
        sample_size: int = 2,
        *,
        model_stub: Optional[ModelStub] = None,
    ) -> None:
        if not isinstance(request_id, str) or not request_id.strip():
            raise ValueError("request_id must be a non-empty string.")
        if isinstance(sample_size, bool) or not isinstance(sample_size, int) or sample_size < 1:
            raise ValueError("sample_size must be a positive integer.")

        resolved_stub = local_model_stub if model_stub is None else model_stub
        if not callable(resolved_stub):
            raise TypeError("model_stub must be callable.")

        self.request_id: str = request_id.strip()
        self.sample_size: int = sample_size
        self._model_stub: ModelStub = resolved_stub
        self.state: str = "pending"
        self.model_calls: int = 0
        self.sample_result: Optional[List[Dict[str, Any]]] = None
        self.history: List[str] = []

    def decide(self, decision: str) -> Dict[str, Any]:
        """Apply a client consent decision (``approve`` or ``deny``)."""
        if not isinstance(decision, str):
            raise TypeError(f"decision must be a string, got {type(decision).__name__}.")
        normalized = decision.strip().lower()
        if normalized not in VALID_DECISIONS:
            raise ValueError(f"Unsupported decision {decision!r}; expected one of {VALID_DECISIONS}.")

        if self.state != "pending":
            raise DuplicateDecisionError(
                f"Request {self.request_id!r} is already completed with state {self.state!r}; "
                f"cannot apply {normalized!r}."
            )

        self.history.append(normalized)
        if normalized == "deny":
            self.state = "denied"
        else:
            self.state = "approved"
            self.sample_result = self._model_stub(self.request_id, self.sample_size)
            self.model_calls += 1

        return self.snapshot()

    def snapshot(self) -> Dict[str, Any]:
        """Return an immutable-like dictionary snapshot of current request state."""
        return {
            "request_id": self.request_id,
            "sample_size": self.sample_size,
            "state": self.state,
            "model_calls": self.model_calls,
            "has_sample": self.sample_result is not None,
            "sample_result": list(self.sample_result) if self.sample_result is not None else None,
            "accepted_decisions": list(self.history),
        }


DEFAULT_SCENARIOS: List[Dict[str, Any]] = [
    {"scenario_id": "approved-once", "decisions": ["approve"], "sample_size": 2},
    {"scenario_id": "denied-once", "decisions": ["deny"], "sample_size": 2},
    {"scenario_id": "duplicate-approve-rejected", "decisions": ["approve", "approve"], "sample_size": 2},
    {"scenario_id": "approve-after-deny-rejected", "decisions": ["deny", "approve"], "sample_size": 2},
    {"scenario_id": "pending-no-decision", "decisions": [], "sample_size": 2},
]

# Explicit expected-result table keyed by normalized decision tuple.
EXPECTED_OUTCOME_TABLE: Dict[Tuple[str, ...], Dict[str, Any]] = {
    ("approve",): {
        "final_state": "approved",
        "model_calls": 1,
        "duplicate_rejected": False,
        "has_sample": True,
    },
    ("deny",): {
        "final_state": "denied",
        "model_calls": 0,
        "duplicate_rejected": False,
        "has_sample": False,
    },
    ("approve", "approve"): {
        "final_state": "approved",
        "model_calls": 1,
        "duplicate_rejected": True,
        "has_sample": True,
    },
    ("deny", "approve"): {
        "final_state": "denied",
        "model_calls": 0,
        "duplicate_rejected": True,
        "has_sample": False,
    },
    (): {
        "final_state": "pending",
        "model_calls": 0,
        "duplicate_rejected": False,
        "has_sample": False,
    },
}


def run_direct_sequence(
    decisions: Sequence[str],
    *,
    request_id: str = "req-1",
    sample_size: int = 2,
    model_stub: Optional[ModelStub] = None,
) -> Dict[str, Any]:
    """Run a sequence of decisions through the direct state-machine implementation."""
    if isinstance(decisions, (str, bytes)):
        raise TypeError("decisions must be a sequence of decision strings, not str/bytes.")

    req = ClientSamplingRequest(request_id, sample_size=sample_size, model_stub=model_stub)
    duplicate_rejected = False
    rejected_decisions: List[str] = []

    for decision in decisions:
        try:
            req.decide(decision)
        except DuplicateDecisionError:
            duplicate_rejected = True
            rejected_decisions.append(decision)

    snap = req.snapshot()
    return {
        "final_state": snap["state"],
        "model_calls": snap["model_calls"],
        "duplicate_rejected": duplicate_rejected,
        "has_sample": snap["has_sample"],
        "rejected_decisions": rejected_decisions,
        "sample_result": snap["sample_result"],
    }


def independent_reference_eval(decisions: Sequence[str]) -> Dict[str, Any]:
    """Simpler stateless reference calculation / table lookup for identical inputs."""
    if isinstance(decisions, (str, bytes)):
        raise TypeError("decisions must be a sequence of decision strings, not str/bytes.")
    normalized = tuple(
        d.strip().lower() if isinstance(d, str) else _raise_type_error(d) for d in decisions
    )
    for item in normalized:
        if item not in VALID_DECISIONS:
            raise ValueError(f"Unsupported decision {item!r}; expected one of {VALID_DECISIONS}.")

    if normalized in EXPECTED_OUTCOME_TABLE:
        return dict(EXPECTED_OUTCOME_TABLE[normalized])

    if not normalized:
        return {"final_state": "pending", "model_calls": 0, "duplicate_rejected": False, "has_sample": False}

    first = normalized[0]
    if first == "approve":
        return {
            "final_state": "approved",
            "model_calls": 1,
            "duplicate_rejected": len(normalized) > 1,
            "has_sample": True,
        }
    return {
        "final_state": "denied",
        "model_calls": 0,
        "duplicate_rejected": len(normalized) > 1,
        "has_sample": False,
    }


def _raise_type_error(bad_item: Any) -> str:
    raise TypeError(f"decision must be a string, got {type(bad_item).__name__}.")


def compare_direct_vs_reference(
    scenarios: Sequence[Dict[str, Any]] = DEFAULT_SCENARIOS,
    *,
    reference_fn: Optional[Callable[[Sequence[str]], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Compare direct state-machine execution against the independent reference/table."""
    if isinstance(scenarios, (str, bytes, dict)):
        raise TypeError("scenarios must be a sequence of scenario dicts.")
    scenario_list = list(scenarios)
    if not scenario_list:
        raise ValueError("scenarios must contain at least one scenario.")

    ref_eval = independent_reference_eval if reference_fn is None else reference_fn
    if not callable(ref_eval):
        raise TypeError("reference_fn must be callable.")

    comparisons: List[Dict[str, Any]] = []
    mismatches: List[str] = []

    for item in scenario_list:
        scenario_id = item["scenario_id"]
        decisions = list(item["decisions"])
        sample_size = int(item.get("sample_size", 2))

        direct = run_direct_sequence(
            decisions,
            request_id=scenario_id,
            sample_size=sample_size,
        )
        reference = ref_eval(decisions)

        keys = ("final_state", "model_calls", "duplicate_rejected", "has_sample")
        direct_core = {k: direct[k] for k in keys}
        reference_core = {k: reference[k] for k in keys}
        matches = direct_core == reference_core
        if not matches:
            mismatches.append(scenario_id)

        comparisons.append(
            {
                "scenario_id": scenario_id,
                "decisions": decisions,
                "sample_size": sample_size,
                "direct": direct_core,
                "independent_reference": reference_core,
                "matches": matches,
                "sample_result": direct["sample_result"],
            }
        )

    return {
        "mode": "deterministic_local_state_machine_mock (mock model_stub, no network/real model)",
        "all_match": len(mismatches) == 0,
        "mismatches": mismatches,
        "total_scenarios": len(comparisons),
        "comparisons": comparisons,
        "unverified_real_behaviors": list(UNVERIFIED_REAL_BEHAVIORS),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for running the R39-T043 consent state-machine lab."""
    parser = argparse.ArgumentParser(
        description="Run client-side model sampling consent state machine and reference comparison."
    )
    parser.add_argument(
        "--decisions",
        default=None,
        help="Optional comma-separated decisions for a single run (e.g. approve,approve or deny).",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=2,
        help="Sample size when running a single --decisions sequence (default: 2).",
    )
    parser.add_argument(
        "--expected-state",
        default=None,
        help="Optional expected final_state for single run; exits non-zero on mismatch.",
    )
    parser.add_argument(
        "--expected-calls",
        type=int,
        default=None,
        help="Optional expected model_calls for single run; exits non-zero on mismatch.",
    )

    args = parser.parse_args(argv)
    try:
        if args.decisions is not None:
            decisions = [tok.strip() for tok in args.decisions.split(",") if tok.strip()]
            payload = compare_direct_vs_reference(
                [{"scenario_id": "cli-run", "decisions": decisions, "sample_size": args.sample_size}]
            )
            entry = payload["comparisons"][0]
            if args.expected_state is not None and entry["direct"]["final_state"] != args.expected_state:
                print(
                    f"Assertion failed: expected state {args.expected_state!r}, got {entry['direct']['final_state']!r}",
                    file=sys.stderr,
                )
                return 1
            if args.expected_calls is not None and entry["direct"]["model_calls"] != args.expected_calls:
                print(
                    f"Assertion failed: expected calls {args.expected_calls}, got {entry['direct']['model_calls']}",
                    file=sys.stderr,
                )
                return 1
            if not payload["all_match"]:
                print(f"Comparison mismatch: {payload['mismatches']}", file=sys.stderr)
                return 1
        else:
            payload = compare_direct_vs_reference()
            if not payload["all_match"]:
                print(f"Comparison mismatch: {payload['mismatches']}", file=sys.stderr)
                return 1

        print(json.dumps(payload, indent=2))
        return 0
    except (TypeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
