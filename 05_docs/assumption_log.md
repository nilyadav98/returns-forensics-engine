# Assumption Log
## Returns Forensics Engine — All External Numbers with Sources

Every number used in the ROI model, narrative framing, and benchmarks is documented here.

---

## Data Assumptions

| # | Assumption | Value | Source | Confidence |
|---|---|---|---|---|
| 1 | Dataset proxy validity | Olist Brazilian marketplace ≈ Indian D2C electronics structurally | Project judgment | Medium |
| 2 | Return proxy definition | is_return_signal = canceled OR (score≤2 AND len≥15) OR (score≤3 AND return keywords) | Derived from data | High |
| 3 | Baseline quarter | 2017Q3 — lowest return rate in dataset | Empirical | High |
| 4 | Peak quarter | 2018Q1 — highest return rate in dataset | Empirical | High |
| 5 | Baseline return rate | 10.2% | Olist data analysis | High |
| 6 | Peak return rate | 16.5% | Olist data analysis | High |
| 7 | Total return signals | 11,032 of 99,224 reviews | Olist data analysis | High |
| 8 | Rise in percentage points | +6.3pp | Derived (16.5% - 10.2%) | High |

---

## Financial Assumptions

| # | Assumption | Value | Source | Confidence |
|---|---|---|---|---|
| 9 | Total margin impact | ₹18 Crore | Illustrative — Indian D2C electronics margin benchmarks | Low |
| 10 | Average order value | ~₹1,500 | Indian consumer electronics D2C market estimate | Low |
| 11 | Gross margin rate | ~40% | Indian D2C electronics industry average | Low |
| 12 | Currency overlay | BRL → INR conversion for narrative | RBI exchange rate + margin assumption | Low |

**Note:** The ₹18Cr figure is illustrative framing for the Indian D2C narrative. The analytical findings (attribution, hotspots, classification) are derived entirely from the real Olist data.

---

## Intervention ROI Benchmarks

### Intervention 1 — Fulfillment Process Fix

| Parameter | Value | Source |
|---|---|---|
| Investment estimate | ₹0.8 Crore | Process redesign + training cost estimate |
| Wrong-item reduction rate | 55–70% | APQC Order Fulfillment Error Rate Benchmark, 2023 |
| Revenue recovery | ₹6.2 Crore (base) | Derived from wrong-item contribution × margin × reduction rate |
| ROI | 7.8x | Derived |
| Source URL | apqc.org/benchmarking | — |

### Intervention 2 — Packaging Redesign

| Parameter | Value | Source |
|---|---|---|
| Target SKUs | 12 high-transit-damage SKUs | Hotspot analysis |
| Investment estimate | ₹1.2 Crore | Packaging redesign capex estimate |
| Damage reduction rate | 45–65% | Sealed Air E-Commerce Packaging ROI Study, 2022 |
| Revenue recovery | ₹3.1 Crore (base) | Derived from transit-damage contribution × margin × reduction rate |
| ROI | 2.6x | Derived |
| Source | sealedair.com/resources | — |

### Intervention 3 — Carrier SLA Renegotiation

| Parameter | Value | Source |
|---|---|---|
| Target carriers | Carrier-B, Carrier-D | Hotspot analysis |
| Investment estimate | ₹0.5 Crore | Negotiation + monitoring cost estimate |
| Performance improvement | 30–50% reduction in transit damage returns | CSCMP State of Logistics Report, 2023 |
| Revenue recovery | ₹1.8 Crore (base) | Derived |
| ROI | 3.6x | Derived |
| Source | cscmp.org/state-of-logistics | — |

### Intervention 4 — Quality Investigation

| Parameter | Value | Source |
|---|---|---|
| Target SKUs | 4 defect-heavy SKUs | Hotspot analysis (PRODUCT_DEFECT class) |
| Investment estimate | ₹0.3 Crore | QA investigation + supplier audit cost |
| Defect reduction rate | 40–60% | iQMS Cost of Quality Benchmark, 2023 |
| Revenue recovery | ₹1.4 Crore (base) | Derived |
| ROI | 4.7x | Derived |
| Source | iqms.com/resources | — |

---

## Classifier Assumptions

| # | Assumption | Value | Source |
|---|---|---|---|
| 13 | Validation set size | 300 reviews | Project design |
| 14 | Stratified sampling method | 6 strata × 50 reviews | Project design |
| 15 | Ground truth labeling | Hand-labeled by project author | Primary |
| 16 | Overall accuracy | 84.5% | Validation run |
| 17 | TRANSIT_DAMAGE precision | 94% | Validation run |
| 18 | WRONG_ITEM precision | 92% | Validation run |
| 19 | Precision target | ≥85% on highest-stakes classes | Project target |
| 20 | PRODUCT_DEFECT precision | 73% — below target, acceptable given n=12 support | Validation run |

---

## Synthetic Overlay Assumptions

| # | Assumption | Value | Rationale |
|---|---|---|---|
| 21 | Carrier mapping | Seller IDs → Carrier-A through E via MOD 5 hash | Deterministic, reproducible |
| 22 | Tier-1 states | SP, RJ, MG | Analogous to Mumbai/Delhi/Bangalore by population/GDP |
| 23 | Tier-2 states | RS, PR, SC, BA, GO | Mid-tier Brazilian states |
| 24 | Tier-3 states | All others | Analogous to Indian Tier-3 cities |
| 25 | Electronics category filter | computers_accessories, telephony, electronics, watches_gifts, audio, tablets_printing_image | Most analogous to Indian D2C electronics |

---

## Hotspot Detection Assumptions

| # | Assumption | Value | Rationale |
|---|---|---|---|
| 26 | Minimum order volume | ≥8 orders | Below this, 100% return rate from 1 extra return — statistically meaningless |
| 27 | Minimum return rate | ≥50% | ~5x baseline — clearly anomalous |
| 28 | Baseline for comparison | 10.2% (2017Q3) | Empirically derived trough |
