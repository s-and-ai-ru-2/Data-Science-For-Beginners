"""Fictional cloud security rubric checker comparing direct evaluation vs reference table."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

REQUIRED_FIELDS: tuple[str, ...] = ("asset", "threat", "control", "residual_risk")

THREAT_CONTROL_KEYWORDS: dict[str, tuple[str, ...]] = {
    "token_leak": ("token", "rotate", "secret", "iam", "key"),
    "unencrypted_storage": ("encrypt", "kms", "tls", "key", "backup"),
    "public_exposure": ("auth", "acl", "private", "firewall", "rbac", "access"),
}

FICTIONAL_SCENARIOS: tuple[dict[str, str], ...] = (
    {
        "id": "scenario_1_complete",
        "lesson_section": "Real-time social media sentiment analysis",
        "asset": "fictional_sentiment_stream_event_hub",
        "threat": "unauthorized_stream_api_token_leak",
        "control": "rotate_stream_api_tokens_and_restrict_iam_role",
        "residual_risk": "low_if_token_rotation_logs_are_human_reviewed",
    },
    {
        "id": "scenario_2_missing_asset",
        "lesson_section": "Why Choose the Cloud for Data Science (Storing large amounts of data)",
        "asset": "",
        "threat": "unencrypted_cosmos_storage_backup",
        "control": "enable_storage_encryption_and_key_rotation",
        "residual_risk": "high_until_asset_is_identified",
    },
    {
        "id": "scenario_3_unrelated_control",
        "lesson_section": "Scientific papers analysis",
        "asset": "fictional_paper_corpus_cosmos_store",
        "threat": "unauthorized_public_corpus_exposure",
        "control": "increase_dashboard_chart_font_size",
        "residual_risk": "high_public_exposure_unmitigated",
    },
)

EXPECTED_STATUS_TABLE: dict[tuple[bool, bool, bool], str] = {
    (True, True, True): "PASS",
    (True, True, False): "REVIEW",
    (True, False, True): "FAIL",
    (True, False, False): "FAIL",
    (False, True, True): "FAIL",
    (False, True, False): "FAIL",
    (False, False, True): "FAIL",
    (False, False, False): "FAIL",
}


@dataclass(frozen=True)
class RubricResult:
    scenario_id: str
    status: str
    missing_fields: tuple[str, ...]
    control_relevant: bool
    note: str


def _is_non_empty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _infer_threat_domain(threat: str) -> str | None:
    lowered = threat.lower()
    if "token" in lowered or "credential" in lowered or "leak" in lowered:
        return "token_leak"
    if "unencrypted" in lowered or "encryption" in lowered:
        return "unencrypted_storage"
    if "public" in lowered or "exposure" in lowered or "unauthorized" in lowered:
        return "public_exposure"
    return None


def _control_matches_threat(threat: str, control: str) -> bool:
    if not (_is_non_empty(threat) and _is_non_empty(control)):
        return False
    domain = _infer_threat_domain(threat)
    if domain is None:
        return False
    keywords = THREAT_CONTROL_KEYWORDS[domain]
    lowered_control = control.lower()
    return any(kw in lowered_control for kw in keywords)


def evaluate_scenario_direct(scenario: Mapping[str, object]) -> RubricResult:
    """Direct structural rubric check (completeness + threat-control alignment)."""
    scenario_id = str(scenario.get("id", "unnamed_scenario"))
    missing = tuple(f for f in REQUIRED_FIELDS if not _is_non_empty(scenario.get(f)))
    threat = str(scenario.get("threat", "")) if _is_non_empty(scenario.get("threat")) else ""
    control = str(scenario.get("control", "")) if _is_non_empty(scenario.get("control")) else ""
    relevant = _control_matches_threat(threat, control)

    if missing:
        return RubricResult(
            scenario_id=scenario_id,
            status="FAIL",
            missing_fields=missing,
            control_relevant=relevant,
            note=f"Structural fail: missing {', '.join(missing)}; human review required.",
        )
    if not relevant:
        return RubricResult(
            scenario_id=scenario_id,
            status="REVIEW",
            missing_fields=(),
            control_relevant=False,
            note="Flagged for human review: control appears unrelated to named threat.",
        )
    return RubricResult(
        scenario_id=scenario_id,
        status="PASS",
        missing_fields=(),
        control_relevant=True,
        note="Structural rubric passed; human review still judges explanation quality.",
    )


def evaluate_scenario_table(scenario: Mapping[str, object]) -> str:
    """Simpler independent expected-result table lookup on identical inputs."""
    has_asset = _is_non_empty(scenario.get("asset"))
    has_all_fields = all(_is_non_empty(scenario.get(f)) for f in REQUIRED_FIELDS)
    threat = str(scenario.get("threat", "")) if _is_non_empty(scenario.get("threat")) else ""
    control = str(scenario.get("control", "")) if _is_non_empty(scenario.get("control")) else ""
    relevant = _control_matches_threat(threat, control)
    return EXPECTED_STATUS_TABLE[(has_all_fields, has_asset, relevant)]


def compare_approaches(
    scenarios: Iterable[Mapping[str, object]] = FICTIONAL_SCENARIOS,
) -> list[dict[str, object]]:
    """Run direct evaluator and independent table evaluator on identical scenarios."""
    comparisons: list[dict[str, object]] = []
    for scenario in scenarios:
        direct = evaluate_scenario_direct(scenario)
        table_status = evaluate_scenario_table(scenario)
        comparisons.append(
            {
                "id": direct.scenario_id,
                "direct_status": direct.status,
                "table_status": table_status,
                "agree": direct.status == table_status,
                "missing_fields": list(direct.missing_fields),
                "control_relevant": direct.control_relevant,
            }
        )
    return comparisons


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate fictional cloud scenarios and compare direct vs table checks."
    )
    parser.add_argument(
        "--scenario-id",
        default=None,
        help="Optional scenario id to evaluate; defaults to all three fixtures.",
    )
    args = parser.parse_args(argv)

    selected = [
        s for s in FICTIONAL_SCENARIOS if args.scenario_id is None or s["id"] == args.scenario_id
    ]
    if not selected:
        print(f"ERROR: unknown scenario id {args.scenario_id}")
        return 2

    rows = compare_approaches(selected)
    for row in rows:
        print(
            f"{row['id']}: direct={row['direct_status']} "
            f"table={row['table_status']} agree={row['agree']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
