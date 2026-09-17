from __future__ import annotations

import csv
import copy
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from covenantops.actions import create_decision_action
from covenantops.engine import underwrite


def read_csv(name: str) -> list[dict[str, str]]:
    with (PROJECT_ROOT / "data" / "generated" / name).open(
        newline="", encoding="utf-8"
    ) as handle:
        return list(csv.DictReader(handle))


def case_inputs():
    draw = next(row for row in read_csv("draw_requests.csv") if row["draw_id"] == "DRAW-001")
    snapshot = read_csv("underwriting_snapshots.csv")[0]
    covenants = [row for row in read_csv("covenants.csv") if row["loan_id"] == "LOAN-001"]
    evidence = [row for row in read_csv("evidence_artifacts.csv") if row["cluster_id"] == "CLU-001"]
    assets = [row for row in read_csv("gpu_assets.csv") if row["cluster_id"] == "CLU-001"]
    return draw, snapshot, covenants, evidence, assets


def evaluate(inputs=None):
    values = inputs or case_inputs()
    return underwrite(*values, evaluated_at="2026-09-15T16:00:00+00:00")


def test_golden_case_calculates_ceiling_and_failures() -> None:
    packet, rules = evaluate()
    assert packet.requested_amount_usd == 12_000_000
    assert packet.binding_capacity_count == 240
    assert packet.eligible_draw_usd == 11_250_000
    assert packet.held_amount_usd == 750_000
    assert packet.recommendation == "approve_partial_with_conditions"
    failures = {result.metric for result in rules if result.status == "FAIL"}
    assert failures == {
        "serial_verified_pct",
        "healthy_gpu_pct",
        "customer_invoiced_pct",
        "downside_dscr",
        "customer_concentration_pct",
    }


def test_results_are_reproducible_and_hashed() -> None:
    first, first_rules = evaluate()
    second, second_rules = evaluate()
    assert first == second
    assert first_rules == second_rules
    assert len(first.input_hash) == 64
    assert first.packet_id.startswith("PKT-")


def test_missing_evidence_fails_closed() -> None:
    draw, snapshot, covenants, evidence, assets = case_inputs()
    evidence = [row for row in evidence if row["evidence_type"] != "serial_registry"]
    packet, _ = evaluate((draw, snapshot, covenants, evidence, assets))
    assert packet.recommendation == "hold_pending_evidence"
    assert packet.eligible_draw_usd == 0
    assert "missing_required_evidence:serial_registry" in packet.evidence_issues


def test_duplicate_serial_fails_closed() -> None:
    draw, snapshot, covenants, evidence, assets = case_inputs()
    tampered = copy.deepcopy(assets)
    tampered[1]["serial_number"] = tampered[0]["serial_number"]
    packet, _ = evaluate((draw, snapshot, covenants, evidence, tampered))
    assert packet.recommendation == "hold_pending_evidence"
    assert any(issue.startswith("duplicate_serial:") for issue in packet.evidence_issues)


def test_missing_metric_is_unknown_and_holds() -> None:
    draw, snapshot, covenants, evidence, assets = case_inputs()
    snapshot = dict(snapshot)
    snapshot["base_dscr"] = ""
    packet, rules = evaluate((draw, snapshot, covenants, evidence, assets))
    result = next(rule for rule in rules if rule.metric == "base_dscr")
    assert result.status == "UNKNOWN"
    assert packet.unknown_rules == 1
    assert packet.recommendation == "hold_pending_evidence"


def test_unsupported_operator_is_unknown() -> None:
    draw, snapshot, covenants, evidence, assets = case_inputs()
    covenants = copy.deepcopy(covenants)
    covenants[0]["operator"] = "approximately"
    packet, rules = evaluate((draw, snapshot, covenants, evidence, assets))
    assert rules[0].status == "UNKNOWN"
    assert packet.recommendation == "hold_pending_evidence"


def test_underwriter_can_accept_non_override_partial_recommendation() -> None:
    packet, _ = evaluate()
    action = create_decision_action(
        packet,
        action="approve_partial_with_conditions",
        actor_id="USR-UNDERWRITER-01",
        actor_role="underwriter",
        rationale="Release only against customer-invoiced productive capacity.",
        approved_amount_usd=packet.eligible_draw_usd,
        created_at="2026-09-15T16:15:00+00:00",
    )
    assert action.override is False
    assert action.approved_amount_usd == 11_250_000


def test_analyst_cannot_approve_and_underwriter_cannot_override() -> None:
    packet, _ = evaluate()
    with pytest.raises(PermissionError):
        create_decision_action(
            packet,
            action="approve_partial_with_conditions",
            actor_id="USR-ANALYST-01",
            actor_role="analyst",
            rationale="Attempted approval.",
            approved_amount_usd=packet.eligible_draw_usd,
        )
    with pytest.raises(PermissionError):
        create_decision_action(
            packet,
            action="approve_full",
            actor_id="USR-UNDERWRITER-01",
            actor_role="underwriter",
            rationale="Attempted override.",
            approved_amount_usd=packet.requested_amount_usd,
            override_expiration="2026-10-15",
        )


def test_committee_override_requires_expiration() -> None:
    packet, _ = evaluate()
    with pytest.raises(ValueError):
        create_decision_action(
            packet,
            action="approve_full",
            actor_id="USR-COMMITTEE-01",
            actor_role="credit_committee",
            rationale="Compensating guarantee accepted.",
            approved_amount_usd=packet.requested_amount_usd,
        )
