"""Applied lab R39-T044: Structural rubric checker for low-code cloud risk scenarios.

Extends ``5-Data-Science-In-Cloud/18-Low-Code/README.md`` with three fictional
scenarios encoded as ``asset``, ``threat``, ``control``, and ``residual_risk``
fields tied to named sections of the lesson. Evaluates each scenario through an
explicit four-step pipeline, recording the intermediate state after each step
and enforcing invariants linking those intermediate states to the final verdict.

Simulation / scope notice:
    This checker runs entirely offline on small in-memory fixtures. It verifies
    only the stated structural rubric (field completeness and keyword-domain
    consistency between threat and control). Human review is still required to
    judge the quality, accuracy, and sufficiency of explanations.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

REQUIRED_FIELDS: Tuple[str, ...] = (
    "lesson_section",
    "asset",
    "threat",
    "control",
    "residual_risk",
)

STEP_NAMES: Tuple[str, ...] = (
    "normalize_and_bind_section",
    "check_required_fields",
    "check_threat_control_consistency",
    "derive_verdict",
)

SUPPORTED_LESSON_SECTIONS: Tuple[str, ...] = (
    "2.1 Create an Azure ML workspace",
    "2.2.2 Creating a compute cluster",
    "2.3 Loading the Dataset",
    "3.1 Model deployment",
    "3.2 Endpoint consumption",
)

# Deterministic local mapping from threat topic keywords to related control keywords.
THREAT_CONTROL_RULES: Dict[str, Tuple[Tuple[str, ...], Tuple[str, ...]]] = {
    "endpoint_auth_and_key_exposure": (
        ("unauthorized", "unauthenticated", "api key", "key leak", "endpoint", "scoring"),
        ("authentication", "api key", "key vault", "https", "secret", "rotate", "token"),
    ),
    "compute_cost_and_interruption": (
        ("low-priority", "interrupt", "idle", "compute cost", "cluster"),
        ("minimum nodes", "idle scale-down", "dedicated", "autoscale", "node"),
    ),
    "dataset_exposure_and_schema": (
        ("dataset", "clinical", "schema", "storage", "patient records", "upload"),
        ("access control", "rbac", "schema validation", "encryption", "private", "masking"),
    ),
    "workspace_resource_sprawl": (
        ("workspace", "storage charges", "unused resources", "billing"),
        ("delete", "resource group", "budget", "alert", "cleanup"),
    ),
}

UNVERIFIED_REAL_BEHAVIORS: List[str] = [
    "No Azure ML workspace, compute cluster, Key Vault, or ACI endpoint is created or queried.",
    "No semantic LLM or human-level judgment of explanation depth, clinical safety, or threat-model completeness.",
    "No real Heart Failure dataset I/O, AutoML training, or endpoint HTTP latency/authentication verification.",
]

DEFAULT_SCENARIOS: List[Dict[str, str]] = [
    {
        "scenario_id": "scenario-1-complete-endpoint-auth",
        "lesson_section": "3.2 Endpoint consumption",
        "asset": "Azure Container Instance scoring endpoint URL and primary API key for heart-failure prediction",
        "threat": "Unauthorized scoring requests and patient-data exposure when an unauthenticated HTTP endpoint or hardcoded API key leaks",
        "control": "Enable endpoint authentication in deployment, move the API key into environment variables or Azure Key Vault, and enforce HTTPS",
        "residual_risk": "Low: callers holding valid keys can still overuse the endpoint until keys are rotated",
    },
    {
        "scenario_id": "scenario-2-missing-asset",
        "lesson_section": "2.2.2 Creating a compute cluster",
        "asset": "",
        "threat": "Job interruption or unexpected compute cost when low-priority cluster nodes run without idle scale-down",
        "control": "Set minimum nodes to 0 with an idle scale-down timeout and use dedicated nodes for critical AutoML runs",
        "residual_risk": "Low: active AutoML runs can still incur compute charges up to the configured maximum node count",
    },
    {
        "scenario_id": "scenario-3-unrelated-control",
        "lesson_section": "2.3 Loading the Dataset",
        "asset": "Heart Failure clinical dataset (299 patient records) uploaded to Azure ML workspace storage",
        "threat": "Sensitive clinical attributes or schema mismatches exposed in shared workspace storage during dataset upload",
        "control": "Set minimum compute cluster nodes to 0 so training VMs scale down when idle",
        "residual_risk": "High: unauthorized storage access and boolean schema errors remain unmitigated",
    },
]


def _normalize_text_field(scenario: Mapping[str, Any], key: str) -> str:
    """Validate and normalize an individual string field from a scenario mapping."""
    if key not in scenario or scenario[key] is None:
        return ""
    value = scenario[key]
    if not isinstance(value, str):
        raise TypeError(f"Scenario field '{key}' must be a str or None, got {type(value).__name__}.")
    return value.strip()


def _step_normalize(scenario: Mapping[str, Any]) -> Dict[str, Any]:
    """Step 1: Normalize fields and check whether the referenced section is known."""
    if not isinstance(scenario, Mapping):
        raise TypeError(f"Scenario must be a mapping, got {type(scenario).__name__}.")

    scenario_id = _normalize_text_field(scenario, "scenario_id") or "unnamed-scenario"
    normalized = {field: _normalize_text_field(scenario, field) for field in REQUIRED_FIELDS}
    section = normalized["lesson_section"]
    return {
        "step": STEP_NAMES[0],
        "scenario_id": scenario_id,
        "normalized_fields": normalized,
        "known_lesson_section": section in SUPPORTED_LESSON_SECTIONS,
    }


def _step_check_completeness(step1_state: Dict[str, Any]) -> Dict[str, Any]:
    """Step 2: Check structural completeness across all required fields."""
    fields = step1_state["normalized_fields"]
    present_fields = [field for field in REQUIRED_FIELDS if fields[field]]
    missing_fields = [field for field in REQUIRED_FIELDS if not fields[field]]
    return {
        "step": STEP_NAMES[1],
        "present_fields": present_fields,
        "missing_fields": missing_fields,
        "is_complete": len(missing_fields) == 0,
    }


def _step_check_consistency(
    step1_state: Dict[str, Any], step2_state: Dict[str, Any]
) -> Dict[str, Any]:
    """Step 3: Check whether the control addresses the named threat domain."""
    if not step2_state["is_complete"]:
        return {
            "step": STEP_NAMES[2],
            "evaluated": False,
            "matched_threat_topics": [],
            "matched_control_terms": [],
            "is_consistent": False,
            "reason": "Skipped consistency check because required fields are missing.",
        }

    threat_text = step1_state["normalized_fields"]["threat"].lower()
    control_text = step1_state["normalized_fields"]["control"].lower()

    matched_topics: List[str] = []
    matched_control_terms: List[str] = []
    for topic, (threat_keywords, control_keywords) in THREAT_CONTROL_RULES.items():
        if any(keyword in threat_text for keyword in threat_keywords):
            matched_topics.append(topic)
            for ctrl_kw in control_keywords:
                if ctrl_kw in control_text and ctrl_kw not in matched_control_terms:
                    matched_control_terms.append(ctrl_kw)

    is_consistent = len(matched_topics) > 0 and len(matched_control_terms) > 0
    if not matched_topics:
        reason = "Threat did not match any known rubric topic; flagged for human review."
    elif not matched_control_terms:
        reason = (
            f"Control does not address matched threat topic(s) {matched_topics}; "
            "flagged for human review."
        )
    else:
        reason = (
            f"Control matches threat topic(s) {matched_topics} via terms {matched_control_terms}."
        )

    return {
        "step": STEP_NAMES[2],
        "evaluated": True,
        "matched_threat_topics": matched_topics,
        "matched_control_terms": matched_control_terms,
        "is_consistent": is_consistent,
        "reason": reason,
    }


def _step_derive_verdict(
    step2_state: Dict[str, Any], step3_state: Dict[str, Any]
) -> Dict[str, Any]:
    """Step 4: Derive final structural rubric verdict solely from prior step states."""
    if not step2_state["is_complete"]:
        status = "FAIL"
        rationale = f"Missing required field(s): {step2_state['missing_fields']}."
    elif not step3_state["is_consistent"]:
        status = "FLAG_FOR_REVIEW"
        rationale = step3_state["reason"]
    else:
        status = "PASS"
        rationale = step3_state["reason"]

    return {
        "step": STEP_NAMES[3],
        "status": status,
        "rationale": rationale,
        "human_review_note": "Structural rubric passed/flagged only; human reviewer judges explanation quality.",
    }


def verify_state_invariants(evaluation: Dict[str, Any]) -> None:
    """Assert invariants linking recorded intermediate states to the final output."""
    states = evaluation["intermediate_states"]
    if len(states) != len(STEP_NAMES):
        raise AssertionError(f"Expected {len(STEP_NAMES)} intermediate states, got {len(states)}.")

    observed_steps = tuple(state["step"] for state in states)
    if observed_steps != STEP_NAMES:
        raise AssertionError(f"Step order mismatch: expected {STEP_NAMES}, got {observed_steps}.")

    step1, step2, step3, step4 = states
    present = set(step2["present_fields"])
    missing = set(step2["missing_fields"])
    required = set(REQUIRED_FIELDS)

    if present & missing:
        raise AssertionError(f"Overlap between present and missing fields: {present & missing}.")
    if (present | missing) != required:
        raise AssertionError("Present and missing fields must partition REQUIRED_FIELDS.")
    if step2["is_complete"] != (len(step2["missing_fields"]) == 0):
        raise AssertionError("step2.is_complete disagrees with step2.missing_fields.")

    if not step2["is_complete"] and step3["evaluated"]:
        raise AssertionError("step3 must not mark consistency evaluated when fields are missing.")

    final_status = evaluation["status"]
    if final_status != step4["status"]:
        raise AssertionError(
            f"Final status {final_status!r} disagrees with step4 status {step4['status']!r}."
        )

    if not step2["is_complete"] and final_status != "FAIL":
        raise AssertionError("Incomplete scenario must produce FAIL verdict.")
    if step2["is_complete"] and not step3["is_consistent"] and final_status != "FLAG_FOR_REVIEW":
        raise AssertionError("Complete but inconsistent scenario must produce FLAG_FOR_REVIEW.")
    if step2["is_complete"] and step3["is_consistent"] and final_status != "PASS":
        raise AssertionError("Complete and consistent scenario must produce PASS.")


def verify_suite_invariants(suite_result: Dict[str, Any]) -> None:
    """Assert suite-level invariants across all evaluated scenarios."""
    scenarios = suite_result["scenarios"]
    counts = {"PASS": 0, "FAIL": 0, "FLAG_FOR_REVIEW": 0}
    for item in scenarios:
        verify_state_invariants(item)
        status = item["status"]
        if status not in counts:
            raise AssertionError(f"Unexpected status {status!r}.")
        counts[status] += 1

    summary = suite_result["summary"]
    if summary["total_scenarios"] != len(scenarios):
        raise AssertionError("Summary total_scenarios does not match scenario count.")
    if summary["counts"] != counts:
        raise AssertionError(f"Summary counts {summary['counts']} do not match tallies {counts}.")


def evaluate_scenario(scenario: Mapping[str, Any]) -> Dict[str, Any]:
    """Evaluate one scenario and record intermediate states after each step."""
    step1 = _step_normalize(scenario)
    step2 = _step_check_completeness(step1)
    step3 = _step_check_consistency(step1, step2)
    step4 = _step_derive_verdict(step2, step3)

    result = {
        "scenario_id": step1["scenario_id"],
        "lesson_section": step1["normalized_fields"]["lesson_section"],
        "status": step4["status"],
        "rationale": step4["rationale"],
        "human_review_required": True,
        "rubric_scope": "structural_rubric_only (human review judges explanation quality)",
        "intermediate_states": [step1, step2, step3, step4],
    }
    verify_state_invariants(result)
    return result


def evaluate_scenarios(scenarios: Sequence[Mapping[str, Any]] = DEFAULT_SCENARIOS) -> Dict[str, Any]:
    """Evaluate a non-empty sequence of scenarios and verify suite-level invariants."""
    if isinstance(scenarios, (str, bytes, Mapping)):
        raise TypeError("scenarios must be a sequence of scenario mappings.")
    scenario_list = list(scenarios)
    if not scenario_list:
        raise ValueError("scenarios must contain at least one scenario.")

    evaluated = [evaluate_scenario(item) for item in scenario_list]
    counts = {"PASS": 0, "FAIL": 0, "FLAG_FOR_REVIEW": 0}
    for item in evaluated:
        counts[item["status"]] += 1

    suite_result = {
        "mode": "deterministic_local_rubric_simulation (no Azure ML, LLM, or cloud API)",
        "summary": {
            "total_scenarios": len(evaluated),
            "counts": counts,
            "statuses": [item["status"] for item in evaluated],
        },
        "scenarios": evaluated,
        "unverified_real_behaviors": list(UNVERIFIED_REAL_BEHAVIORS),
    }
    verify_suite_invariants(suite_result)
    return suite_result


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entrypoint for running the R39-T044 structural rubric lab."""
    parser = argparse.ArgumentParser(
        description="Evaluate fictional low-code cloud risk scenarios against a structural rubric."
    )
    parser.add_argument(
        "--scenarios-file",
        default=None,
        help="Optional path to a JSON file containing a list of scenario objects.",
    )
    parser.add_argument(
        "--expected-statuses",
        default=None,
        help="Optional comma-separated expected statuses (e.g. PASS,FAIL,FLAG_FOR_REVIEW).",
    )

    args = parser.parse_args(argv)
    try:
        if args.scenarios_file is not None:
            raw_text = Path(args.scenarios_file).read_text(encoding="utf-8")
            scenarios = json.loads(raw_text)
        else:
            scenarios = DEFAULT_SCENARIOS

        result = evaluate_scenarios(scenarios)

        if args.expected_statuses is not None:
            expected = [token.strip() for token in args.expected_statuses.split(",") if token.strip()]
            actual = result["summary"]["statuses"]
            if actual != expected:
                print(
                    f"Assertion failed: expected statuses {expected}, got {actual}",
                    file=sys.stderr,
                )
                return 1

        print(json.dumps(result, indent=2))
        return 0
    except (AssertionError, OSError, TypeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
