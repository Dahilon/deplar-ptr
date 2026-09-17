# Deplar PTR — Foundry Ontology Specification

## Operational decision

For a pending draw request, should the lender release the full amount, release a
reduced amount, approve with conditions, request evidence, escalate an
exception, or hold the draw?

## Object types

| Object type | Primary key | Purpose |
|---|---|---|
| Borrower | `borrower_id` | Legal borrower and credit relationship |
| Facility | `facility_id` | Physical data-center location |
| GPU Cluster | `cluster_id` | Financeable unit of deployed capacity |
| GPU Asset | `gpu_asset_id` | Individual collateral record |
| Loan Facility | `loan_id` | Credit commitment and loan terms |
| Draw Request | `draw_id` | Capital-release decision awaiting review |
| Covenant | `covenant_id` | Machine-evaluable financing requirement |
| Customer Contract | `contract_id` | Revenue and delivery obligation |
| Evidence Artifact | `evidence_id` | Document or observation supporting a fact |
| Underwriting Snapshot | `draw_id` | Point-in-time reconciled decision inputs |
| Credit Decision | `decision_id` | Human-approved disposition of a draw |
| Remediation Task | `task_id` | Work required to cure an exception |
| Covenant Result | `covenant_id + packet_id` | Versioned rule outcome with evidence |
| Decision Packet | `packet_id` | Immutable recommendation and input hash |

## Link types

```text
Borrower OWNS Facility
Borrower HAS Loan Facility
Facility HOSTS GPU Cluster
GPU Cluster CONTAINS GPU Asset
GPU Cluster SUPPORTS Customer Contract
Loan Facility HAS Draw Request
Loan Facility GOVERNED_BY Covenant
Evidence Artifact SUPPORTS GPU Cluster
Draw Request EVALUATED_BY Underwriting Snapshot
Draw Request RESOLVED_BY Credit Decision
Credit Decision CREATES Remediation Task
Underwriting Snapshot PRODUCES Decision Packet
Decision Packet CONTAINS Covenant Result
Covenant Result SUPPORTED_BY Evidence Artifact
```

## Actions

| Action | Object | Required controls |
|---|---|---|
| Request evidence | Draw Request | Comment and evidence type required |
| Hold draw | Draw Request | Blocking rule or documented override reason |
| Approve partial draw | Draw Request | Calculated ceiling, approver, conditions |
| Accept exception | Covenant | Credit-committee role and expiration date |
| Escalate | Draw Request | Assigned committee and meeting date |
| Create remediation | Credit Decision | Owner, due date, linked failed requirement |

## Role boundary

| Role | Permitted behavior |
|---|---|
| Analyst | Prepare evidence and rerun calculations; cannot approve |
| Underwriter | Accept a recommendation within the calculated ceiling |
| Credit committee | Override with rationale, expiration, and compensating control |
| Portfolio manager | Monitor decisions and remediation; cannot rewrite history |

Decision packets are immutable. Actions append a new decision record rather
than changing the calculated packet. Missing or malformed evidence produces an
`UNKNOWN` result and a hold; it never defaults to a pass.

## Workshop workflow

1. **Review queue:** pending draws ordered by exception severity and amount.
2. **Deal workspace:** requested amount, eligible ceiling, evidence conflicts,
   covenant results, and linked asset records.
3. **Scenario panel:** compare current, cured-capacity, customer-loss, stale-
   telemetry, and collateral-shock states before committing.
4. **Decision panel:** accept, modify within authority, request evidence,
   escalate, or hold through an Action.
5. **Post-decision:** display the append-only audit record and remediation work.

## AI boundary

AIP may extract contractual requirements, reconcile evidence, and draft a credit
memo. It must not set the final decision or silently modify a covenant. Final
decisions are human-controlled Actions; eligibility calculations are
deterministic Functions.

## Classification

All generated business records are `NOTIONAL`. Public-source citations are
`PUBLIC_REFERENCE`. These classifications must remain visible in Workshop.
