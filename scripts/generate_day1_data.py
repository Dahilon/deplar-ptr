#!/usr/bin/env python3
"""Generate the deterministic Day 1 CovenantOps demonstration portfolio."""

from __future__ import annotations

import csv
import random
import sys
from datetime import timedelta
from pathlib import Path
from typing import Iterable, Mapping


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from covenantops.models import (  # noqa: E402
    DATA_CLASSIFICATION,
    DEMO_AS_OF_DATE,
    PortfolioConfig,
)


OUTPUT_DIR = PROJECT_ROOT / "data" / "generated"
RNG_SEED = 20260915


def write_csv(name: str, rows: Iterable[Mapping[str, object]]) -> None:
    materialized = list(rows)
    if not materialized:
        raise ValueError(f"Cannot write empty dataset: {name}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with (OUTPUT_DIR / name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(materialized[0].keys()),
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(materialized)


def add_classification(row: dict[str, object]) -> dict[str, object]:
    return {**row, "data_classification": DATA_CLASSIFICATION}


def build_portfolio() -> dict[str, list[dict[str, object]]]:
    rng = random.Random(RNG_SEED)
    config = PortfolioConfig()

    borrower_names = [
        "Northstar Compute",
        "Redwood Tensor Cloud",
        "Keystone AI Systems",
        "Blue Mesa Compute",
        "Harborline Accelerated Cloud",
    ]
    cities = [
        ("Reno", "NV"),
        ("Hillsboro", "OR"),
        ("Columbus", "OH"),
        ("Abilene", "TX"),
        ("Council Bluffs", "IA"),
    ]

    borrowers = [
        add_classification(
            {
                "borrower_id": f"BOR-{index:03d}",
                "borrower_name": name,
                "founded_year": 2018 + index,
                "credit_status": ["review", "approved", "review", "watch", "approved"][index - 1],
            }
        )
        for index, name in enumerate(borrower_names, start=1)
    ]

    facilities = []
    for index, (city, state) in enumerate(cities, start=1):
        facilities.append(
            add_classification(
                {
                    "facility_id": f"FAC-{index:03d}",
                    "borrower_id": f"BOR-{index:03d}",
                    "facility_name": f"{city} AI Campus",
                    "city": city,
                    "state": state,
                    "contracted_power_mw": [12.0, 18.0, 10.0, 24.0, 16.0][index - 1],
                    "commissioning_status": ["partial", "complete", "partial", "construction", "complete"][index - 1],
                }
            )
        )

    cluster_specs = [
        ("CLU-001", "FAC-001", "H100", 256, 248, 244, 240, "partial"),
        ("CLU-002", "FAC-001", "H200", 128, 128, 126, 126, "complete"),
        ("CLU-003", "FAC-002", "H100", 384, 384, 382, 382, "complete"),
        ("CLU-004", "FAC-002", "B200", 192, 192, 188, 188, "complete"),
        ("CLU-005", "FAC-003", "H200", 256, 252, 249, 248, "partial"),
        ("CLU-006", "FAC-004", "B200", 320, 160, 148, 0, "construction"),
        ("CLU-007", "FAC-005", "H100", 256, 256, 255, 255, "complete"),
        ("CLU-008", "FAC-005", "H200", 128, 128, 128, 128, "complete"),
    ]
    clusters = [
        add_classification(
            {
                "cluster_id": cluster_id,
                "facility_id": facility_id,
                "gpu_model": model,
                "claimed_gpu_count": claimed,
                "serial_verified_count": verified,
                "healthy_gpu_count": healthy,
                "customer_invoiced_count": invoiced,
                "deployment_status": status,
            }
        )
        for cluster_id, facility_id, model, claimed, verified, healthy, invoiced, status in cluster_specs
    ]

    gpu_assets: list[dict[str, object]] = []
    for cluster in clusters:
        claimed = int(cluster["claimed_gpu_count"])
        verified = int(cluster["serial_verified_count"])
        healthy = int(cluster["healthy_gpu_count"])
        invoiced = int(cluster["customer_invoiced_count"])
        for sequence in range(1, claimed + 1):
            is_verified = sequence <= verified
            gpu_assets.append(
                add_classification(
                    {
                        "gpu_asset_id": f"{cluster['cluster_id']}-GPU-{sequence:04d}",
                        "cluster_id": cluster["cluster_id"],
                        "gpu_model": cluster["gpu_model"],
                        "serial_number": f"SN-{cluster['cluster_id']}-{sequence:05d}" if is_verified else "",
                        "serial_verified": str(is_verified).lower(),
                        "health_status": "healthy" if sequence <= healthy else ("offline" if is_verified else "unverified"),
                        "customer_invoiced": str(sequence <= invoiced).lower(),
                        "acquisition_date": f"2026-{1 + (sequence % 6):02d}-{1 + (sequence % 27):02d}",
                    }
                )
            )

    loans = []
    for index in range(1, config.loan_count + 1):
        loans.append(
            add_classification(
                {
                    "loan_id": f"LOAN-{index:03d}",
                    "borrower_id": f"BOR-{index:03d}",
                    "committed_amount_usd": [30_000_000, 55_000_000, 42_000_000, 68_000_000, 48_000_000][index - 1],
                    "advance_rate": [0.70, 0.72, 0.68, 0.65, 0.70][index - 1],
                    "maturity_date": f"2029-{6 + index:02d}-30",
                    "status": "active",
                }
            )
        )

    draw_requests = []
    for index in range(1, config.draw_count + 1):
        loan_number = ((index - 1) % config.loan_count) + 1
        requested = [12_000_000, 8_000_000, 15_000_000, 10_000_000, 11_500_000][loan_number - 1]
        draw_requests.append(
            add_classification(
                {
                    "draw_id": f"DRAW-{index:03d}",
                    "loan_id": f"LOAN-{loan_number:03d}",
                    "draw_number": 1 if index <= config.loan_count else 2,
                    "requested_amount_usd": requested if index <= config.loan_count else round(requested * 0.6),
                    "request_date": (DEMO_AS_OF_DATE - timedelta(days=12 - index)).isoformat(),
                    "decision_status": "pending" if index in {1, 4, 6, 9} else "historical_approved",
                }
            )
        )

    metric_templates = [
        ("serial_verified_pct", ">=", 0.99, "blocking"),
        ("healthy_gpu_pct", ">=", 0.98, "blocking"),
        ("customer_invoiced_pct", ">=", 0.99, "blocking"),
        ("base_dscr", ">=", 1.25, "blocking"),
        ("downside_dscr", ">=", 1.10, "committee_review"),
        ("collateral_coverage", ">=", 1.20, "blocking"),
        ("telemetry_freshness_hours", "<=", 24.0, "blocking"),
        ("customer_concentration_pct", "<=", 0.85, "committee_review"),
    ]
    covenants = []
    for loan_number in range(1, config.loan_count + 1):
        for rule_number, (metric, operator, threshold, severity) in enumerate(metric_templates, start=1):
            covenants.append(
                add_classification(
                    {
                        "covenant_id": f"COV-{loan_number:03d}-{rule_number:02d}",
                        "loan_id": f"LOAN-{loan_number:03d}",
                        "metric": metric,
                        "operator": operator,
                        "threshold": threshold,
                        "severity": severity,
                        "source_id": "SRC-001" if rule_number <= 3 else "SRC-003",
                        "rule_origin": "NOTIONAL_RULE_INSPIRED_BY_PUBLIC_REFERENCE",
                    }
                )
            )

    customer_contracts = []
    for index, cluster in enumerate(clusters, start=1):
        customer_contracts.append(
            add_classification(
                {
                    "contract_id": f"CON-{index:03d}",
                    "cluster_id": cluster["cluster_id"],
                    "customer_name": ["Atlas Models", "Meridian AI", "Civic Labs", "Forge Robotics"][index % 4],
                    "contracted_gpu_count": cluster["claimed_gpu_count"],
                    "monthly_revenue_usd": round(int(cluster["claimed_gpu_count"]) * rng.uniform(1_650, 2_350), 2),
                    "start_date": "2026-07-01",
                    "end_date": "2029-06-30",
                    "status": "active" if cluster["deployment_status"] != "construction" else "pending_delivery",
                }
            )
        )

    evidence = []
    for cluster in clusters:
        for evidence_type, status in [
            ("equipment_invoice", "accepted"),
            ("serial_registry", "accepted" if int(cluster["serial_verified_count"]) == int(cluster["claimed_gpu_count"]) else "exception"),
            ("commissioning_report", "accepted" if cluster["deployment_status"] == "complete" else "exception"),
            ("customer_invoice_report", "accepted" if int(cluster["customer_invoiced_count"]) == int(cluster["claimed_gpu_count"]) else "exception"),
        ]:
            evidence.append(
                add_classification(
                    {
                        "evidence_id": f"EVD-{len(evidence) + 1:04d}",
                        "cluster_id": cluster["cluster_id"],
                        "evidence_type": evidence_type,
                        "evidence_status": status,
                        "observed_at": DEMO_AS_OF_DATE.isoformat(),
                        "source_document": f"NOTIONAL_{cluster['cluster_id']}_{evidence_type}.pdf",
                        "human_verified": "false",
                    }
                )
            )

    telemetry = []
    for cluster in clusters:
        claimed = int(cluster["claimed_gpu_count"])
        baseline_healthy = int(cluster["healthy_gpu_count"])
        for day_offset in range(config.telemetry_days):
            date_value = DEMO_AS_OF_DATE - timedelta(days=(config.telemetry_days - 1 - day_offset))
            variation = rng.choice([-2, -1, 0, 0, 0, 1])
            online = max(0, min(claimed, baseline_healthy + variation))
            telemetry.append(
                add_classification(
                    {
                        "cluster_id": cluster["cluster_id"],
                        "observed_date": date_value.isoformat(),
                        "online_gpu_count": online,
                        "availability_pct": round(online / claimed, 6),
                        "average_temperature_c": round(rng.uniform(55.0, 76.0), 2),
                        "average_utilization_pct": round(rng.uniform(0.58, 0.91), 4),
                        "telemetry_source": "SYNTHETIC_SENSOR_FEED",
                    }
                )
            )

    underwriting_snapshots = [
        add_classification(
            {
                "draw_id": "DRAW-001",
                "cluster_id": "CLU-001",
                "claimed_gpu_count": 256,
                "serial_verified_count": 248,
                "healthy_gpu_count": 244,
                "customer_invoiced_count": 240,
                "base_dscr": 1.42,
                "downside_dscr": 0.94,
                "collateral_coverage": 1.31,
                "telemetry_freshness_hours": 2,
                "customer_concentration_pct": 0.92,
                "expected_decision": "approve_partial_with_conditions",
            }
        )
    ]

    return {
        "borrowers.csv": borrowers,
        "facilities.csv": facilities,
        "gpu_clusters.csv": clusters,
        "gpu_assets.csv": gpu_assets,
        "loans.csv": loans,
        "draw_requests.csv": draw_requests,
        "covenants.csv": covenants,
        "customer_contracts.csv": customer_contracts,
        "evidence_artifacts.csv": evidence,
        "gpu_telemetry_daily.csv": telemetry,
        "underwriting_snapshots.csv": underwriting_snapshots,
    }


def main() -> None:
    datasets = build_portfolio()
    for filename, rows in datasets.items():
        write_csv(filename, rows)
    print(f"Generated {len(datasets)} datasets in {OUTPUT_DIR}")
    for filename, rows in datasets.items():
        print(f"  {filename}: {len(rows):,} rows")


if __name__ == "__main__":
    main()
