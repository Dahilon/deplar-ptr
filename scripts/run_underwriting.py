#!/usr/bin/env python3
"""Run the golden Deplar PTR underwriting case and materialize outputs."""

from __future__ import annotations

import csv
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from covenantops.engine import RuleResult, packet_as_dict, underwrite  # noqa: E402
from covenantops.models import DEMO_AS_OF_DATE  # noqa: E402

DATA_DIR = PROJECT_ROOT / "data" / "generated"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
EVALUATED_AT = f"{DEMO_AS_OF_DATE.isoformat()}T16:00:00+00:00"


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def run_case(snapshot_overrides: dict[str, Any] | None = None):
    draw = next(row for row in read_csv("draw_requests.csv") if row["draw_id"] == "DRAW-001")
    snapshot = next(
        row for row in read_csv("underwriting_snapshots.csv") if row["draw_id"] == "DRAW-001"
    )
    if snapshot_overrides:
        snapshot.update({key: str(value) for key, value in snapshot_overrides.items()})
    covenants = [row for row in read_csv("covenants.csv") if row["loan_id"] == draw["loan_id"]]
    evidence = [
        row for row in read_csv("evidence_artifacts.csv")
        if row["cluster_id"] == snapshot["cluster_id"]
    ]
    assets = [
        row for row in read_csv("gpu_assets.csv")
        if row["cluster_id"] == snapshot["cluster_id"]
    ]
    return underwrite(
        draw,
        snapshot,
        covenants,
        evidence,
        assets,
        evaluated_at=EVALUATED_AT,
    )


def rule_row(result: RuleResult) -> dict[str, Any]:
    row = asdict(result)
    row["evidence_ids"] = "|".join(result.evidence_ids)
    return row


def render_memo(packet, rules: list[RuleResult]) -> str:
    failed = [rule for rule in rules if rule.status != "PASS"]
    lines = [
        "# Deplar PTR — Underwriting Decision Packet",
        "",
        f"- **Packet:** `{packet.packet_id}`",
        f"- **Draw:** `{packet.draw_id}`",
        f"- **Classification:** `{packet.data_classification}`",
        f"- **Requested:** `${packet.requested_amount_usd:,.2f}`",
        f"- **Eligible ceiling:** `${packet.eligible_draw_usd:,.2f}`",
        f"- **Amount held:** `${packet.held_amount_usd:,.2f}`",
        f"- **Binding productive capacity:** `{packet.binding_capacity_count}` GPUs",
        f"- **Engine recommendation:** `{packet.recommendation}`",
        "",
        "## Deterministic findings",
        "",
        "The draw ceiling is proportional to the smallest of serial-verified, healthy, "
        "and customer-invoiced GPU counts. No language model performs this calculation.",
        "",
    ]
    for rule in failed:
        evidence = ", ".join(rule.evidence_ids) or "no evidence linked"
        lines.append(
            f"- **{rule.status} — {rule.metric}:** {rule.reason}; evidence: {evidence}."
        )
    lines.extend(
        [
            "",
            "## Assumptions and limitations",
            "",
            "- All transaction, asset, contract, and telemetry records are NOTIONAL.",
            "- Thresholds are prototype policies inspired by public references, not legal terms.",
            "- The recommendation is decision support and does not release funds.",
            "",
            "## Human decision required",
            "",
            "An authorized underwriter or credit committee must accept, modify, escalate, "
            "or reject this recommendation through a governed Action with rationale.",
            "",
            f"Input SHA-256: `{packet.input_hash}`",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    packet, rules = run_case()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "decision_packet.json").write_text(
        json.dumps(packet_as_dict(packet), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    write_csv(OUTPUT_DIR / "covenant_results.csv", [rule_row(rule) for rule in rules])
    scenarios = [
        ("current", {}),
        ("all_capacity_verified", {
            "serial_verified_count": 256,
            "healthy_gpu_count": 256,
            "customer_invoiced_count": 256,
        }),
        ("customer_loss", {"customer_invoiced_count": 192, "downside_dscr": 0.72}),
        ("telemetry_stale", {"telemetry_freshness_hours": 72}),
        ("resale_value_shock", {"collateral_coverage": 0.89}),
    ]
    scenario_rows = []
    for name, overrides in scenarios:
        scenario_packet, _ = run_case(overrides)
        scenario_rows.append(
            {
                "scenario": name,
                "requested_amount_usd": scenario_packet.requested_amount_usd,
                "eligible_draw_usd": scenario_packet.eligible_draw_usd,
                "held_amount_usd": scenario_packet.held_amount_usd,
                "recommendation": scenario_packet.recommendation,
                "failed_blocking_rules": scenario_packet.failed_blocking_rules,
                "failed_review_rules": scenario_packet.failed_review_rules,
                "data_classification": scenario_packet.data_classification,
            }
        )
    write_csv(OUTPUT_DIR / "scenario_comparison.csv", scenario_rows)
    (OUTPUT_DIR / "underwriting_memo.md").write_text(
        render_memo(packet, rules), encoding="utf-8"
    )
    print(f"Draw: {packet.draw_id}")
    print(f"Requested: ${packet.requested_amount_usd:,.2f}")
    print(f"Eligible ceiling: ${packet.eligible_draw_usd:,.2f}")
    print(f"Held: ${packet.held_amount_usd:,.2f}")
    print(f"Recommendation: {packet.recommendation}")
    print(f"Rule failures: {sum(rule.status == 'FAIL' for rule in rules)}")
    print(f"Outputs: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
