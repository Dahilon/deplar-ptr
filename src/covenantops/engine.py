"""Deterministic, fail-closed underwriting logic for Deplar PTR."""

from __future__ import annotations

import hashlib
import json
import operator
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

from .models import DATA_CLASSIFICATION, percentage

SUPPORTED_OPERATORS = {">=": operator.ge, "<=": operator.le, "==": operator.eq}
CAPACITY_METRICS = {
    "serial_verified_pct": "serial_verified_count",
    "healthy_gpu_pct": "healthy_gpu_count",
    "customer_invoiced_pct": "customer_invoiced_count",
}
REQUIRED_EVIDENCE = {
    "equipment_invoice",
    "serial_registry",
    "commissioning_report",
    "customer_invoice_report",
}


@dataclass(frozen=True)
class RuleResult:
    covenant_id: str
    metric: str
    observed_value: float | None
    operator: str
    threshold: float
    status: str
    severity: str
    evidence_ids: tuple[str, ...]
    reason: str
    evaluated_at: str
    rule_version: str = "1.0"
    data_classification: str = DATA_CLASSIFICATION


@dataclass(frozen=True)
class DecisionPacket:
    packet_id: str
    draw_id: str
    loan_id: str
    cluster_id: str
    requested_amount_usd: float
    eligible_draw_usd: float
    held_amount_usd: float
    binding_capacity_count: int
    recommendation: str
    failed_blocking_rules: int
    failed_review_rules: int
    unknown_rules: int
    evidence_status: str
    evidence_issues: tuple[str, ...]
    evaluated_at: str
    calculation_version: str
    input_hash: str
    data_classification: str = DATA_CLASSIFICATION


def canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def validate_evidence(
    evidence_rows: Iterable[Mapping[str, Any]],
) -> tuple[str, tuple[str, ...], dict[str, tuple[str, ...]]]:
    rows = list(evidence_rows)
    by_type = {str(row.get("evidence_type")): row for row in rows}
    issues = [
        f"missing_required_evidence:{evidence_type}"
        for evidence_type in sorted(REQUIRED_EVIDENCE - set(by_type))
    ]
    for evidence_type, row in by_type.items():
        if not row.get("evidence_id") or not row.get("observed_at"):
            issues.append(f"malformed_evidence:{evidence_type}")
    links = {
        "serial_verified_pct": tuple(
            str(by_type[k]["evidence_id"])
            for k in ("equipment_invoice", "serial_registry")
            if k in by_type and by_type[k].get("evidence_id")
        ),
        "healthy_gpu_pct": tuple(
            str(by_type[k]["evidence_id"])
            for k in ("commissioning_report",)
            if k in by_type and by_type[k].get("evidence_id")
        ),
        "customer_invoiced_pct": tuple(
            str(by_type[k]["evidence_id"])
            for k in ("customer_invoice_report",)
            if k in by_type and by_type[k].get("evidence_id")
        ),
    }
    return ("invalid" if issues else "complete", tuple(issues), links)


def validate_assets(asset_rows: Iterable[Mapping[str, Any]]) -> tuple[str, ...]:
    seen: dict[str, str] = {}
    issues: list[str] = []
    for row in asset_rows:
        asset_id = str(row.get("gpu_asset_id", "unknown"))
        serial = str(row.get("serial_number", "")).strip()
        verified = str(row.get("serial_verified", "")).lower() == "true"
        if verified and not serial:
            issues.append(f"verified_asset_missing_serial:{asset_id}")
        if serial:
            if serial in seen:
                issues.append(f"duplicate_serial:{serial}:{seen[serial]}:{asset_id}")
            else:
                seen[serial] = asset_id
    return tuple(issues)


def derive_metrics(snapshot: Mapping[str, Any]) -> dict[str, float | None]:
    try:
        claimed = float(snapshot["claimed_gpu_count"])
    except (KeyError, TypeError, ValueError):
        claimed = 0.0
    metrics: dict[str, float | None] = {}
    for metric, count_field in CAPACITY_METRICS.items():
        try:
            metrics[metric] = percentage(float(snapshot[count_field]), claimed)
        except (KeyError, TypeError, ValueError):
            metrics[metric] = None
    for metric in (
        "base_dscr",
        "downside_dscr",
        "collateral_coverage",
        "telemetry_freshness_hours",
        "customer_concentration_pct",
    ):
        try:
            metrics[metric] = float(snapshot[metric])
        except (KeyError, TypeError, ValueError):
            metrics[metric] = None
    return metrics


def evaluate_rules(
    covenants: Iterable[Mapping[str, Any]],
    metrics: Mapping[str, float | None],
    evidence_links: Mapping[str, tuple[str, ...]],
    evaluated_at: str,
) -> list[RuleResult]:
    results = []
    for covenant in covenants:
        metric = str(covenant["metric"])
        symbol = str(covenant["operator"])
        observed = metrics.get(metric)
        try:
            threshold = float(covenant["threshold"])
        except (TypeError, ValueError):
            threshold = float("nan")
        if observed is None:
            status, reason = "UNKNOWN", "Required source value is missing or invalid."
        elif symbol not in SUPPORTED_OPERATORS:
            status, reason = "UNKNOWN", f"Unsupported covenant operator: {symbol}"
        else:
            status = "PASS" if SUPPORTED_OPERATORS[symbol](observed, threshold) else "FAIL"
            reason = f"Observed {metric}={observed:.6f} {symbol} threshold={threshold:.6f}"
        results.append(
            RuleResult(
                covenant_id=str(covenant["covenant_id"]),
                metric=metric,
                observed_value=observed,
                operator=symbol,
                threshold=threshold,
                status=status,
                severity=str(covenant["severity"]),
                evidence_ids=evidence_links.get(metric, ()),
                reason=reason,
                evaluated_at=evaluated_at,
            )
        )
    return results


def underwrite(
    draw: Mapping[str, Any],
    snapshot: Mapping[str, Any],
    covenants: Iterable[Mapping[str, Any]],
    evidence_rows: Iterable[Mapping[str, Any]],
    asset_rows: Iterable[Mapping[str, Any]],
    *,
    evaluated_at: str | None = None,
) -> tuple[DecisionPacket, list[RuleResult]]:
    timestamp = evaluated_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    covenant_rows = list(covenants)
    evidence = list(evidence_rows)
    assets = list(asset_rows)
    evidence_status, evidence_issues, evidence_links = validate_evidence(evidence)
    asset_issues = validate_assets(assets)
    all_issues = tuple((*evidence_issues, *asset_issues))
    if asset_issues:
        evidence_status = "invalid"
    metrics = derive_metrics(snapshot)
    rule_results = evaluate_rules(covenant_rows, metrics, evidence_links, timestamp)

    claimed = max(int(float(snapshot.get("claimed_gpu_count", 0) or 0)), 0)
    capacity_counts = []
    for field in CAPACITY_METRICS.values():
        try:
            capacity_counts.append(max(int(float(snapshot[field])), 0))
        except (KeyError, TypeError, ValueError):
            capacity_counts.append(0)
    binding_count = min(capacity_counts, default=0)
    requested = max(float(draw.get("requested_amount_usd", 0) or 0), 0.0)
    eligible = round(requested * binding_count / claimed, 2) if claimed else 0.0
    blocking_failures = sum(
        result.status == "FAIL" and result.severity == "blocking"
        for result in rule_results
    )
    review_failures = sum(
        result.status == "FAIL" and result.severity == "committee_review"
        for result in rule_results
    )
    unknown = sum(result.status == "UNKNOWN" for result in rule_results)
    if evidence_status != "complete" or unknown:
        recommendation, eligible = "hold_pending_evidence", 0.0
    elif eligible <= 0:
        recommendation = "hold"
    elif blocking_failures or review_failures or eligible < requested:
        recommendation = "approve_partial_with_conditions"
    else:
        recommendation = "approve_full"

    input_payload = {
        "draw": dict(draw),
        "snapshot": dict(snapshot),
        "covenants": covenant_rows,
        "evidence": evidence,
        "assets": assets,
    }
    input_hash = canonical_hash(input_payload)
    packet_core = {
        "draw_id": str(draw["draw_id"]),
        "loan_id": str(draw["loan_id"]),
        "cluster_id": str(snapshot["cluster_id"]),
        "input_hash": input_hash,
        "evaluated_at": timestamp,
    }
    packet = DecisionPacket(
        packet_id=f"PKT-{canonical_hash(packet_core)[:16].upper()}",
        draw_id=packet_core["draw_id"],
        loan_id=packet_core["loan_id"],
        cluster_id=packet_core["cluster_id"],
        requested_amount_usd=requested,
        eligible_draw_usd=eligible,
        held_amount_usd=round(requested - eligible, 2),
        binding_capacity_count=binding_count,
        recommendation=recommendation,
        failed_blocking_rules=blocking_failures,
        failed_review_rules=review_failures,
        unknown_rules=unknown,
        evidence_status=evidence_status,
        evidence_issues=all_issues,
        evaluated_at=timestamp,
        calculation_version="1.0",
        input_hash=input_hash,
    )
    return packet, rule_results


def packet_as_dict(packet: DecisionPacket) -> dict[str, Any]:
    return asdict(packet)
