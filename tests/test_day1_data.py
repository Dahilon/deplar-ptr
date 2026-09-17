from __future__ import annotations

import csv
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PROJECT_ROOT.parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from covenantops.models import DATA_CLASSIFICATION, PortfolioConfig


def read_csv(name: str) -> list[dict[str, str]]:
    path = PROJECT_ROOT / "data" / "generated" / name
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_expected_day1_dimensions() -> None:
    config = PortfolioConfig()
    assert len(read_csv("borrowers.csv")) == config.borrower_count
    assert len(read_csv("facilities.csv")) == config.facility_count
    assert len(read_csv("gpu_clusters.csv")) == config.cluster_count
    assert len(read_csv("loans.csv")) == config.loan_count
    assert len(read_csv("draw_requests.csv")) == config.draw_count
    assert len(read_csv("covenants.csv")) == config.covenant_count
    assert len(read_csv("gpu_telemetry_daily.csv")) == config.cluster_count * config.telemetry_days


def test_every_generated_record_is_explicitly_notional() -> None:
    generated = PROJECT_ROOT / "data" / "generated"
    for path in generated.glob("*.csv"):
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        assert rows, f"{path.name} must not be empty"
        assert all(row["data_classification"] == DATA_CLASSIFICATION for row in rows)


def test_primary_relationships_resolve() -> None:
    borrower_ids = {row["borrower_id"] for row in read_csv("borrowers.csv")}
    facility_ids = {row["facility_id"] for row in read_csv("facilities.csv")}
    cluster_ids = {row["cluster_id"] for row in read_csv("gpu_clusters.csv")}
    loan_ids = {row["loan_id"] for row in read_csv("loans.csv")}

    assert all(row["borrower_id"] in borrower_ids for row in read_csv("facilities.csv"))
    assert all(row["facility_id"] in facility_ids for row in read_csv("gpu_clusters.csv"))
    assert all(row["cluster_id"] in cluster_ids for row in read_csv("gpu_assets.csv"))
    assert all(row["loan_id"] in loan_ids for row in read_csv("draw_requests.csv"))
    assert all(row["loan_id"] in loan_ids for row in read_csv("covenants.csv"))


def test_northstar_golden_case_contains_intended_discrepancies() -> None:
    snapshot = read_csv("underwriting_snapshots.csv")[0]
    assert snapshot["draw_id"] == "DRAW-001"
    assert int(snapshot["claimed_gpu_count"]) == 256
    assert int(snapshot["serial_verified_count"]) == 248
    assert int(snapshot["healthy_gpu_count"]) == 244
    assert int(snapshot["customer_invoiced_count"]) == 240
    assert float(snapshot["base_dscr"]) > 1.25
    assert float(snapshot["downside_dscr"]) < 1.10
    assert snapshot["expected_decision"] == "approve_partial_with_conditions"


def test_public_sources_are_references_not_notional_business_records() -> None:
    source_path = PROJECT_ROOT / "data" / "public" / "source_registry.csv"
    with source_path.open(newline="", encoding="utf-8") as handle:
        sources = list(csv.DictReader(handle))
    assert len(sources) >= 5
    assert all(row["data_classification"] == "PUBLIC_REFERENCE" for row in sources)
    assert all(row["url"].startswith("https://") for row in sources)
