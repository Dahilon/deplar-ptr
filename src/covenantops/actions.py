"""Human-controlled decision actions and append-only audit records."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from .engine import DecisionPacket, canonical_hash
from .models import DATA_CLASSIFICATION

ALLOWED_ACTIONS = {
    "approve_full",
    "approve_partial_with_conditions",
    "hold",
    "request_evidence",
    "escalate_exception",
}
APPROVER_ROLES = {"underwriter", "credit_committee"}


@dataclass(frozen=True)
class DecisionAction:
    action_id: str
    packet_id: str
    draw_id: str
    action: str
    actor_id: str
    actor_role: str
    rationale: str
    approved_amount_usd: float
    override: bool
    override_expiration: str | None
    created_at: str
    data_classification: str = DATA_CLASSIFICATION


def create_decision_action(
    packet: DecisionPacket,
    *,
    action: str,
    actor_id: str,
    actor_role: str,
    rationale: str,
    approved_amount_usd: float,
    override_expiration: str | None = None,
    created_at: str | None = None,
) -> DecisionAction:
    if action not in ALLOWED_ACTIONS:
        raise ValueError(f"Unsupported action: {action}")
    if actor_role not in APPROVER_ROLES:
        raise PermissionError(f"Role cannot approve credit decisions: {actor_role}")
    if not rationale.strip():
        raise ValueError("A decision rationale is required")
    if approved_amount_usd < 0 or approved_amount_usd > packet.requested_amount_usd:
        raise ValueError("Approved amount must be between zero and the requested draw")
    if action == "approve_partial_with_conditions" and not (
        0 < approved_amount_usd < packet.requested_amount_usd
    ):
        raise ValueError("A partial approval must be positive and below the request")
    if action in {"hold", "request_evidence", "escalate_exception"} and approved_amount_usd != 0:
        raise ValueError(f"{action} cannot release funds")
    override = action != packet.recommendation or approved_amount_usd > packet.eligible_draw_usd
    if override and actor_role != "credit_committee":
        raise PermissionError("Only the credit committee may override the recommendation")
    if override and not override_expiration:
        raise ValueError("An override expiration date is required")
    timestamp = created_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    core = {
        "packet_id": packet.packet_id,
        "action": action,
        "actor_id": actor_id,
        "created_at": timestamp,
    }
    return DecisionAction(
        action_id=f"ACT-{canonical_hash(core)[:16].upper()}",
        packet_id=packet.packet_id,
        draw_id=packet.draw_id,
        action=action,
        actor_id=actor_id,
        actor_role=actor_role,
        rationale=rationale.strip(),
        approved_amount_usd=round(approved_amount_usd, 2),
        override=override,
        override_expiration=override_expiration,
        created_at=timestamp,
    )


def action_as_dict(action: DecisionAction) -> dict[str, object]:
    return asdict(action)
