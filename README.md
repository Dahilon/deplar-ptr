# Deplar PTR

**Deplar PTR** is a prototype physical-technology risk platform. Its first
workflow, **CovenantOps**, helps a lender decide whether a GPU-infrastructure
draw should be released, reduced, conditioned, or held.

The project deliberately separates three kinds of truth:

- **Contract truth:** what the credit and customer agreements require.
- **Physical truth:** which financed assets exist, where they are, and whether
  they are operating.
- **Economic truth:** which capacity is invoiced, producing cash flow, and able
  to service debt.

Day 1 establishes a reproducible data foundation and the Foundry Ontology
design. All borrower, facility, contract, asset, draw, evidence, and telemetry
records are fictional and carry `data_classification=NOTIONAL`. Public source
records contain only citations and factual modeling guidance.

> **Evidence boundary:** Deplar PTR currently demonstrates the software and
> decision model using notional transactions. It does not yet contain real
> borrower telemetry, contracts, collateral records, or lender decisions.
> Public sources inform the schema and scenario design; they do not validate
> the generated portfolio or its thresholds.

## Generate the Day 1 portfolio

From the repository root:

```bash
python3 machine_capacity_underwriter/scripts/generate_day1_data.py
pytest machine_capacity_underwriter/tests
```

Generated CSV files are written to
`machine_capacity_underwriter/data/generated/`.

## Golden demo case

`Northstar Compute` requests a draw against a 256-GPU cluster. The application
claims that the deployment is complete, but the generated evidence contains
only 248 verified serial numbers, 244 healthy GPUs, and 240 customer-invoiced
GPUs. Base-case DSCR passes while downside DSCR fails. Later stages will connect
these facts to deterministic covenant evaluation, AIP document extraction, and
human-controlled Foundry Actions.

## Scope

This is decision-support software, not a lender, valuation service, legal
opinion, or automated credit decision. No real borrower or confidential
financial data is included.

## Project record

See [`docs/PROJECT_LEDGER.md`](docs/PROJECT_LEDGER.md) for the authoritative
record of what was built, evidence status, decisions, test results, known gaps,
and the next milestone.
