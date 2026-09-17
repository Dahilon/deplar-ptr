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

## AI boundary

AIP may extract contractual requirements, reconcile evidence, and draft a credit
memo. It must not set the final decision or silently modify a covenant. Final
decisions are human-controlled Actions; eligibility calculations are
deterministic Functions.

## Classification

All generated business records are `NOTIONAL`. Public-source citations are
`PUBLIC_REFERENCE`. These classifications must remain visible in Workshop.
