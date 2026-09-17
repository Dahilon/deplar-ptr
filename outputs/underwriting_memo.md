# Deplar PTR — Underwriting Decision Packet

- **Packet:** `PKT-8F4881BFBBE7C64A`
- **Draw:** `DRAW-001`
- **Classification:** `NOTIONAL`
- **Requested:** `$12,000,000.00`
- **Eligible ceiling:** `$11,250,000.00`
- **Amount held:** `$750,000.00`
- **Binding productive capacity:** `240` GPUs
- **Engine recommendation:** `approve_partial_with_conditions`

## Deterministic findings

The draw ceiling is proportional to the smallest of serial-verified, healthy, and customer-invoiced GPU counts. No language model performs this calculation.

- **FAIL — serial_verified_pct:** Observed serial_verified_pct=0.968750 >= threshold=0.990000; evidence: EVD-0001, EVD-0002.
- **FAIL — healthy_gpu_pct:** Observed healthy_gpu_pct=0.953125 >= threshold=0.980000; evidence: EVD-0003.
- **FAIL — customer_invoiced_pct:** Observed customer_invoiced_pct=0.937500 >= threshold=0.990000; evidence: EVD-0004.
- **FAIL — downside_dscr:** Observed downside_dscr=0.940000 >= threshold=1.100000; evidence: no evidence linked.
- **FAIL — customer_concentration_pct:** Observed customer_concentration_pct=0.920000 <= threshold=0.850000; evidence: no evidence linked.

## Assumptions and limitations

- All transaction, asset, contract, and telemetry records are NOTIONAL.
- Thresholds are prototype policies inspired by public references, not legal terms.
- The recommendation is decision support and does not release funds.

## Human decision required

An authorized underwriter or credit committee must accept, modify, escalate, or reject this recommendation through a governed Action with rationale.

Input SHA-256: `ec9c7c90fc6e2d3b5a4c29fcc7bd8c3180cdb31ac6cad65244e2d9fdbec12c02`
