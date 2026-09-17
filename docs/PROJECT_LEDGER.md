# Deplar PTR Project Ledger

This is the authoritative build record for Deplar PTR. Update it whenever a
material feature, data source, test, Foundry object, limitation, or product
decision changes. The purpose is to preserve evidence and prevent the demo
story from becoming stronger than the actual product.

## Project identity

- **Project:** Deplar PTR
- **First workflow:** CovenantOps
- **One-line description:** Operational underwriting software that reconciles
  contracts, physical machine evidence, telemetry, and cash-flow obligations
  before capital is released against compute infrastructure.
- **Initial user:** Private-credit underwriter or portfolio manager financing
  GPU infrastructure.
- **Initial decision:** Release, reduce, condition, escalate, or hold a draw.
- **Repository target:** `Dahilon/deplar-ptr`
- **Current phase:** Day 1.1 — executable underwriting and governance foundation

## Evidence classification

| Classification | Meaning | Current use |
|---|---|---|
| `NOTIONAL` | Fictional record created for the prototype | All borrowers, loans, assets, telemetry, contracts, covenants, and decisions |
| `PUBLIC_REFERENCE` | Real, publicly accessible source used for modeling guidance | SEC disclosures, AWS pricing, and MLPerf references |
| `REAL_PUBLIC_DATA` | Real observation downloaded from an authoritative public source | None yet |
| `REAL_PARTNER_DATA` | Permissioned operational or financial data from a design partner | None yet |

### Honest Day 1 data statement

The operating portfolio is **not real transaction data**. It is deterministic,
notional data designed to exercise an underwriting workflow. Five public
references are real, but the current software stores only their citations and
the modeling lesson taken from them. It does not yet extract their full terms,
verify the citations automatically, or reproduce a real loan decision.

That means Day 1 proves that we can define and validate a coherent data model.
It does **not** prove product-market fit, underwriting accuracy, lender demand,
or performance on real infrastructure.

## Build log

### Day 1 — Foundation

**Completed**

- Created a self-contained project under `machine_capacity_underwriter/`.
- Defined three truth layers: contract, physical, and economic.
- Built a deterministic generator using a fixed seed and as-of date.
- Generated 5 borrowers, 5 facilities, 8 GPU clusters, 1,920 GPU assets,
  5 loans, 10 draw requests, 40 covenants, 8 customer contracts, 32 evidence
  artifacts, 720 daily telemetry records, and 1 underwriting snapshot.
- Added explicit data classification to every generated row.
- Created a public-source registry with five references.
- Specified the initial Foundry Ontology, object links, Actions, permissions,
  and human-decision boundary.
- Added a data dictionary and five validation tests.

**Golden scenario**

Northstar Compute requests funding against 256 claimed H100 GPUs. Only 248
serials are verified, 244 GPUs are healthy, and 240 are customer-invoiced.
Base-case DSCR is 1.42 while downside DSCR is 0.94. Customer concentration is
92%. These planted conflicts are intended to force an evidence-backed partial
approval or hold rather than a superficial green score.

**Verification**

- Deplar PTR tests: 5 passed
- Existing PTR-Build-Now tests: 22 passed
- Python bytecode compilation: passed
- Verified environment: Python 3.14.6, NumPy 2.4.4, pandas 3.0.2
- Existing overdose project changed: no

### Day 1.1 — Executable underwriting

**Completed locally**

- Added deterministic derivation of eight covenant metrics.
- Added versioned rule evaluation with `PASS`, `FAIL`, and fail-closed `UNKNOWN`.
- Linked capacity tests to evidence artifact identifiers.
- Added required-evidence, malformed-evidence, missing-serial, and duplicate-
  serial checks.
- Calculated the eligible draw ceiling from the smallest serial-verified,
  healthy, and customer-invoiced capacity count.
- Created a hashed, immutable decision packet with a stable input fingerprint.
- Added five deterministic scenarios: current, fully cured capacity, customer
  loss, stale telemetry, and collateral-value shock.
- Generated a credit memo that separates calculations, assumptions, and the
  required human decision.
- Added role-governed decision Actions: analysts cannot approve; underwriters
  cannot exceed the calculated ceiling; only a credit committee can override,
  and an override requires rationale and expiration.
- Added an append-only notional decision log and linked remediation tasks.
- Added an AIP extraction evaluation plan with accuracy and abstention gates.

**Golden result**

- Requested draw: $12,000,000
- Binding productive capacity: 240 of 256 GPUs
- Eligible ceiling: $11,250,000
- Held amount: $750,000
- Failed rules: serial verification, healthy capacity, customer-invoiced
  capacity, downside DSCR, and customer concentration
- Recommendation: partial approval with conditions
- Remediation: serial reconciliation, equipment cure, and invoice reconciliation

**Verification**

- Deplar PTR tests: 14 passed
- Existing PTR-Build-Now tests: 22 passed
- Missing evidence test: holds with zero eligibility
- Duplicate serial test: holds with zero eligibility
- Missing metric test: returns `UNKNOWN` and holds
- Unsupported operator test: returns `UNKNOWN` and holds
- Role and override authorization tests: passed

## Decisions and rationale

| Decision | Rationale | Revisit when |
|---|---|---|
| Use notional borrower data | Real credit agreements, asset registries, and telemetry are confidential; synthetic data permits a safe prototype | A lender or operator grants permissioned sample data |
| Keep public evidence separate from generated records | Prevents fictional thresholds from being presented as contractual facts | Automated document extraction carries citations and confidence |
| Make rules deterministic | Eligibility and covenant outcomes must be reproducible and auditable | Never replace final arithmetic with an LLM |
| Use AIP for extraction and explanation only | AI can accelerate review but must not silently set covenants or approve capital | Governance and human approval remain explicit |
| Model individual GPU assets | Serial-level collateral is the core reconciliation problem | Test whether actual lenders operate at cluster, rack, or serial grain |
| Separate Deplar PTR from the overdose project | They solve unrelated decisions and need independent product narratives | Do not merge them |

## Known gaps

1. No real document ingestion, OCR, term extraction, or citation validation.
2. No real telemetry connector, serial registry, customer invoice, or payment
   data.
3. Thresholds are prototype assumptions, not lender-approved credit policy.
4. No interviews proving the workflow matches an underwriter's actual process.
5. No Foundry datasets, transforms, Ontology objects, Actions, or Workshop app
   have been deployed for this new project yet.
6. Local role and override rules are tested, but Foundry permissions and Action
   submission criteria have not been deployed or tested.
7. No historical backtest against defaults, covenant breaches, or recoveries.
8. The eligible-draw formula is a transparent prototype policy, not a validated
   borrowing-base methodology.
9. “PTR” is a working brand element and needs a final expanded meaning and
    trademark/domain check before public launch.

## Day 1 improvement gate

Day 1 is improved only when all of the following are true:

- The covenant evaluator calculates every rule from source fields.
- Every outcome includes observed value, threshold, operator, status, severity,
  evidence link, and calculation timestamp.
- The eligible draw ceiling is derived from verified/invoiced capacity rather
  than manually entered.
- The golden scenario produces the expected failed rules automatically.
- Tampered or missing evidence fails closed.
- Tests cover boundary values, missing data, contradictory data, and
  deterministic regeneration.
- A generated credit memo clearly separates facts, calculations, assumptions,
  and human judgment.

## Next implementation sequence

### Day 1.1 — Make the foundation executable

Completed locally. Deployment into Foundry remains outstanding.

### Day 2 — Real document workflow

1. Download and preserve permitted public filings locally with provenance.
2. Extract relevant clauses with page/section citations.
3. Compare extracted terms with human-reviewed structured terms.
4. Measure extraction precision; do not claim success without an evaluation set.

### Day 3 — Foundry operationalization

1. Load source datasets and transforms.
2. Materialize the Ontology and links.
3. Implement governed Actions and an append-only decision log.
4. Build a Workshop review queue around the golden exception.
5. Add AIP-assisted evidence review with citations and confidence.

## Product evidence still required

The largest uncertainty is not engineering. It is whether real infrastructure
lenders experience this exact reconciliation problem frequently enough, and
with enough financial consequence, to adopt a new workflow. The fastest useful
test is five structured interviews with credit underwriters, asset-backed
lenders, data-center finance professionals, or infrastructure insurers. Strong
evidence would be access to a redacted diligence checklist, a sample borrowing-
base calculation, or a commitment to test the prototype. Compliments alone do
not count.

## Change-log template

Copy this section for each subsequent work session:

```text
Date:
Objective:
Files/features changed:
Data added and classification:
Tests run and results:
Foundry changes:
Claims now supported:
Claims still unsupported:
New risks or assumptions:
Next falsifiable milestone:
Git commit:
```
