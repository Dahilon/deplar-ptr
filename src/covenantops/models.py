"""Shared configuration and validation helpers for the notional portfolio."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


DATA_CLASSIFICATION = "NOTIONAL"
DEMO_AS_OF_DATE = date(2026, 9, 15)


@dataclass(frozen=True)
class PortfolioConfig:
    """Deterministic dimensions for the Day 1 portfolio."""

    borrower_count: int = 5
    facility_count: int = 5
    cluster_count: int = 8
    loan_count: int = 5
    draw_count: int = 10
    covenant_count: int = 40
    telemetry_days: int = 90


def percentage(numerator: float, denominator: float) -> float:
    """Return a stable decimal percentage, avoiding division by zero."""

    if denominator <= 0:
        return 0.0
    return round(numerator / denominator, 6)
