# Returns Forensics Engine
### Attribution-Based Diagnostic for a ₹18Cr D2C Returns Problem

> **Built for:** PwC AC India — Operations & Supply Chain Consulting Intern Application  
> **Author:** Swapnil | Electronics & Instrumentation, BITS Pilani Goa  
> **Stack:** Python · Alteryx Designer · Excel · SQL

---

## The Problem

A consumer electronics D2C brand (modeled on boAt/Noise/Boult) saw its return rate spike from **10.2% to 16.5%** in a single quarter — a **6.3 percentage point rise** translating to an estimated **₹18 Crore in margin erosion**. Leadership needed to allocate a ₹4 Crore remediation budget but had no defensible basis for the allocation.

Return reason codes were buried in unstructured free text. Nobody had isolated whether the spike was driven by product defects, transit damage, fulfillment errors, buyer remorse, or spec mismatch. The organization was flying blind.

---

## The Solution

The **Returns Forensics Engine** is a three-layer analytical pipeline that:

1. **Classifies** every return into one of 5 root-cause classes using free-text analysis
2. **Decomposes** the return-rate spike by cause via an attribution waterfall
3. **Surfaces** interaction hotspots — specific SKU × Carrier × Geography combinations driving outsized returns
4. **Produces** a ranked intervention portfolio with ROI per action

---

## Key Findings

### The spike was a fulfillment crisis, not a quality problem

| Cause | Contribution | Share of Rise |
|---|---|---|
| **Wrong Item (Fulfillment Error)** | **+3.8pp** | **60.3%** |
| Product Defect | +1.1pp | 17.5% |
| Spec Mismatch | +0.8pp | 12.7% |
| Transit Damage | +0.5pp | 7.9% |
| Buyer Remorse | +0.1pp | 1.6% |

Wrong Item errors drove **60% of the spike** — a warehouse picking/packing process breakdown that scaled badly with volume growth. This reframe changes the entire intervention strategy away from quality investment toward fulfillment process redesign.

### 20 hotspots with return rates of 78–100%

The worst: `computers_accessories_54d7ad` on Carrier-B, Tier-1 cities — **100% return rate** across 8 orders, all wrong-item. 35 SKUs appear in wrong-item hotspots repeatedly, ruling out one-off human error and pointing to a labeling or SKU-similarity problem in the warehouse.

### ₹12.5Cr recoverable against ₹4.1Cr investment — 3.5x ROI

| Intervention | Investment | Recovery | ROI | Timeline |
|---|---|---|---|---|
| Fulfillment Process Fix | ₹0.8Cr | ₹6.2Cr | **7.8x** | 30 days |
| Packaging Redesign (12 SKUs) | ₹1.2Cr | ₹3.1Cr | 2.6x | 60 days |
| Carrier SLA Renegotiation | ₹0.5Cr | ₹1.8Cr | 3.6x | 45 days |
| Quality Investigation (4 SKUs) | ₹0.3Cr | ₹1.4Cr | 4.7x | 90 days |
| **Total** | **₹2.8Cr** | **₹12.5Cr** | **3.5x** | **90 days** |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 1 — TEXT CLASSIFICATION (Python)                         │
│  99,224 reviews → 5-class keyword scorer → classified_returns   │
│  Validated: 84.5% accuracy · 94% Transit Damage precision       │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│  LAYER 2 — ATTRIBUTION & HOTSPOT DETECTION (Alteryx)            │
│  6-table join → time-cohort waterfall → SKU×Carrier×Geo flags   │
│  Output: attribution_table.csv · hotspots_top20.csv             │
└─────────────────────┬───────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────┐
│  LAYER 3 — INTERVENTION ROI MODEL (Excel, 9 tabs)               │
│  4 interventions · Low/Base/High scenarios · cited benchmarks   │
│  Output: Returns_Forensics_Diagnostic.xlsx                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Deliverables

| Artifact | Description |
|---|---|
| `classify.py` | Python text classification engine — 5-class keyword scorer |
| `validate_classifier.py` | Validation against 300 hand-labeled samples |
| `01_alteryx/workflows/01_classification_pipeline.yxmd` | Alteryx Phase 3 workflow |
| `01_alteryx/workflows/02_attribution_pipeline.yxmd` | Alteryx Phase 4 attribution + hotspot pipeline |
| `Returns_Forensics_Diagnostic.xlsx` | 9-tab Excel diagnostic workbook |
| `Executive_Brief.pdf` | One-page executive brief |
| `02_labels/labeled_validation_set.csv` | 300 hand-labeled ground truth samples |
| `00_data/processed/attribution_table.csv` | Quarterly return attribution by cause |
| `00_data/processed/hotspots_top20.csv` | Top 20 hotspot combinations |

---

## Classifier Performance

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| NO_RETURN_SIGNAL | 85% | 92% | 88% | 118 |
| WRONG_ITEM | 92% | 80% | 86% | 91 |
| **TRANSIT_DAMAGE** | **94%** | **100%** | **97%** | 45 |
| PRODUCT_DEFECT | 73% | 67% | 70% | 12 |
| SPEC_MISMATCH | 74% | 56% | 64% | 25 |
| BUYER_REMORSE | 50% | 72% | 57% | 18 |
| **Overall Accuracy** | | | **84.5%** | **309** |

Target: ≥85% precision on Transit Damage → **Achieved: 94%**  
Target: ≥75% overall accuracy → **Achieved: 84.5%**

---

## Reproducibility

### Setup
```bash
git clone https://github.com/YOUR_USERNAME/returns-forensics-engine
cd returns-forensics-engine
pip install pandas scikit-learn
```

### Data
Download the Olist Brazilian E-Commerce dataset from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place all 9 CSVs in `00_data/raw/`.

### Run Classification
```bash
python classify.py
```
Output: `00_data/processed/classified_returns.csv`

### Validate Classifier
```bash
python validate_classifier.py
```
Output: Precision/recall report + confusion matrix

### Attribution Pipeline
Open `01_alteryx/workflows/02_attribution_pipeline.yxmd` in Alteryx Designer.  
Input: `00_data/processed/classified_returns.csv`  
Output: `00_data/processed/attribution_table.csv` + `hotspots_top20.csv`

---

## Data Note — Synthetic Overlay

The Olist dataset is a Brazilian marketplace for general goods, used here as a **structurally identical proxy** for an Indian D2C electronics brand. The analytical methodology (classification, attribution, hotspot detection) is fully transferable. The following elements are a documented synthetic overlay:

- INR values and ₹18Cr narrative → illustrative, based on Indian electronics margin benchmarks
- Brazilian states → Indian Tier 1/2/3 mapping (SP/RJ/MG = Tier-1)
- Seller IDs → 5 fictional carriers (A–E) via deterministic hash
- Product categories → electronics SKU naming convention

All overlay assumptions are documented in `05_docs/assumption_log.md` and Tab 9 of the Excel workbook.

---

## Project Structure

```
returns-forensics-engine/
├── 00_data/
│   ├── raw/                    # Olist CSVs (download from Kaggle)
│   ├── interim/                # Alteryx intermediate outputs
│   └── processed/              # Final CSVs feeding Excel
├── 01_alteryx/
│   ├── workflows/              # .yxmd workflow files
│   └── screenshots/            # Canvas captures
├── 02_labels/
│   ├── strata_samples/         # 6 stratified sample CSVs
│   └── labeled_validation_set.csv
├── 03_excel/                   # Excel diagnostic workbook
├── 04_brief/                   # Executive brief PDF
├── 05_docs/
│   ├── methodology.md
│   ├── assumption_log.md
│   └── classifier_validation.md
├── classify.py                 # Text classification engine
├── validate_classifier.py      # Classifier validation
├── profile.py                  # Data profiling script
├── extract_samples.py          # Stratified sampling script
└── README.md
```

---

## Contact

**Swapnil** | f20231067@goa.bits-pilani.ac.in  
B.Tech Electronics & Instrumentation | BITS Pilani Goa Campus
