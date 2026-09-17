#!/usr/bin/env python3
"""Record an explicitly notional human decision and remediation work."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from covenantops.actions import action_as_dict, create_decision_action  # noqa: E402
from covenantops.engine import DecisionPacket  # noqa: E402

OUTPUT_DIR = PROJECT_ROOT / "outputs"


def load_packet() -> DecisionPacket:
    raw = json.loads((OUTPUT_DIR / "decision_packet.json").read_text(encoding="utf-8"))
    raw["evidence_issues"] = tuple(raw["evidence_issues"])
    return DecisionPacket(**raw)


def main() -> None:
    packet = load_packet()
    action = create_decision_action(
        packet,
        action="approve_partial_with_conditions",
        actor_id="USR-UNDERWRITER-DEMO",
        actor_role="underwriter",
        rationale=(
            "Release only the amount supported by customer-invoiced productive "
            "capacity; retain the balance until exceptions are cured."
        ),
        approved_amount_usd=packet.eligible_draw_usd,
        created_at="2026-09-15T16:15:00+00:00",
    )
    log_path = OUTPUT_DIR / "decision_log.jsonl"
    existing = []
    if log_path.exists():
        existing = [
            json.loads(line)
            for line in log_path.read_text(encoding="utf-8").splitlines()
        ]
    if not any(row["action_id"] == action.action_id for row in existing):
        existing.append(action_as_dict(action))
    log_path.write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in existing),
        encoding="utf-8",
    )

    tasks = [
        {
            "task_id": "TASK-DRAW-001-01",
            "draw_id": packet.draw_id,
            "action_id": action.action_id,
            "task": "Provide eight missing GPU serial records",
            "owner_role": "borrower_operations",
            "due_date": "2026-09-22",
            "status": "open",
            "data_classification": "NOTIONAL",
        },
        {
            "task_id": "TASK-DRAW-001-02",
            "draw_id": packet.draw_id,
            "action_id": action.action_id,
            "task": "Restore or replace twelve GPUs below healthy capacity threshold",
            "owner_role": "facility_operations",
            "due_date": "2026-09-22",
            "status": "open",
            "data_classification": "NOTIONAL",
        },
        {
            "task_id": "TASK-DRAW-001-03",
            "draw_id": packet.draw_id,
            "action_id": action.action_id,
            "task": "Reconcile sixteen GPUs not supported by customer invoices",
            "owner_role": "borrower_finance",
            "due_date": "2026-09-22",
            "status": "open",
            "data_classification": "NOTIONAL",
        },
    ]
    with (OUTPUT_DIR / "remediation_tasks.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(tasks[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(tasks)
    print(f"Recorded notional action {action.action_id}")
    print(f"Approved: ${action.approved_amount_usd:,.2f}")
    print(f"Remediation tasks: {len(tasks)}")


if __name__ == "__main__":
    main()
