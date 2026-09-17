# Deplar PTR Day 1 Data Dictionary

## Public reference data

`data/public/source_registry.csv` records the primary public sources used to
design notional rules and scenarios. It is not a claim that a particular public
agreement governs any fictional borrower.

## Generated datasets

| Dataset | Grain |
|---|---|
| `borrowers.csv` | One fictional borrower |
| `facilities.csv` | One fictional physical campus |
| `gpu_clusters.csv` | One financed deployment cluster |
| `gpu_assets.csv` | One claimed GPU asset |
| `loans.csv` | One fictional loan commitment |
| `draw_requests.csv` | One funding request |
| `covenants.csv` | One machine-evaluable rule |
| `customer_contracts.csv` | One cluster-level customer contract |
| `evidence_artifacts.csv` | One evidence record |
| `gpu_telemetry_daily.csv` | One cluster-day observation |
| `underwriting_snapshots.csv` | One reconciled draw-review snapshot |

## Truth layers

- **Contract truth:** loans, covenants, customer contracts, and draw requests.
- **Physical truth:** facilities, clusters, assets, evidence, and telemetry.
- **Economic truth:** customer invoicing, collateral coverage, and DSCR fields.

## Known planted exceptions

The golden `DRAW-001` / `CLU-001` scenario intentionally contains:

- 256 claimed GPUs
- 248 serial-verified GPUs
- 244 healthy GPUs
- 240 customer-invoiced GPUs
- 1.42 base-case DSCR
- 0.94 downside DSCR
- 92% customer concentration

These are fictional values designed to exercise the future decision engine.
