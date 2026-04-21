# Methodology Documentation
## Returns Forensics Engine

---

## 1. Dataset

**Source:** Olist Brazilian E-Commerce Public Dataset (Kaggle)  
**Link:** kaggle.com/datasets/olistbr/brazilian-ecommerce  
**Size:** 99,224 orders, 9 relational tables, 2016Q3–2018Q3  
**Usage:** Structural proxy for Indian D2C electronics. Methodology is transferable; monetary and geographic values use a documented synthetic overlay.

### Tables Used
| Table | Rows | Key Join Field |
|---|---|---|
| olist_orders_dataset | 99,441 | order_id |
| olist_order_reviews_dataset | 99,224 | order_id |
| olist_order_items_dataset | 112,650 | order_id, product_id, seller_id |
| olist_products_dataset | 32,951 | product_id |
| olist_sellers_dataset | 3,095 | seller_id |
| olist_customers_dataset | 99,441 | customer_id |
| product_category_name_translation | 71 | product_category_name |

---

## 2. Return Proxy Definition

Olist has no explicit `is_returned` field. The return signal is defined as:

```
is_return_signal = TRUE if ANY of:
  Rule 1: order_status = 'canceled'
  Rule 2: review_score ≤ 2 AND comment length ≥ 15 characters
  Rule 3: review_score ≤ 3 AND comment contains return-intent keywords
           (devolv|trocar|cancelar|reembolso|estorn|nao quero|não quero)
```

**Result:** 11,032 return signals out of 99,224 reviews (11.13%)

**Limitation:** This is a proxy. Some return signals may be non-return complaints. Some actual returns may not be captured (e.g., customers who returned silently without reviewing). This is documented in Tab 9 of the Excel workbook.

---

## 3. Taxonomy Design

### Five Return Cause Classes

| Class | Definition | Priority in Tie |
|---|---|---|
| WRONG_ITEM | Wrong SKU, color, model, size, or quantity shipped | 1 (highest) |
| TRANSIT_DAMAGE | Physical damage during shipping — packaging or product | 2 |
| PRODUCT_DEFECT | Functional failure — item doesn't work as intended | 3 |
| SPEC_MISMATCH | Item works but doesn't match listing description/photos | 4 |
| BUYER_REMORSE | Changed mind, found better price, no product fault | 5 (lowest) |

Plus: **NO_RETURN_SIGNAL** — review does not indicate a return cause (late delivery, positive review, non-delivery, etc.)

### Priority Rules (Disambiguation)
When multiple signals are present in one review:
1. WRONG_ITEM takes priority over all others
2. TRANSIT_DAMAGE takes priority over PRODUCT_DEFECT
3. If customer explicitly states product is functional → not PRODUCT_DEFECT
4. If customer explicitly states "product does what it promises" → BUYER_REMORSE not SPEC_MISMATCH
5. "Comprei errado" (I bought wrong) → BUYER_REMORSE regardless of other signals
6. Positive use of "arrependi" (e.g., "regret not buying sooner") → NO_RETURN_SIGNAL

---

## 4. Classification Engine

### Approach
Rule-based keyword scoring in Python. Each of 5 classes has a weighted keyword dictionary. Multiple keywords can fire per review; weights are additive. The class with the highest total score wins.

### Scoring Logic
```python
score_class = sum(weight for keyword in class_keywords if keyword in comment)
assigned_class = argmax(score_defect, score_transit, score_wrongitem, 
                        score_mismatch, score_remorse)
```

### High-Confidence Override
If max_score ≥ 4 (high-confidence keyword match), the class is assigned regardless of the return_signal flag. This captures cases where transit damage or wrong item is evident from text even when the review score is 3–4 stars.

### Standard Path
If max_score < 4, the return_signal flag is required. If no return signal and low score → NO_RETURN_SIGNAL.

### Text Preprocessing
- Lowercase normalization via Alteryx Data Cleanse Pro (AMP engine)
- Leading/trailing whitespace removal
- Invisible character stripping (emoji, non-printable Unicode)
- Language: Portuguese (no translation — keywords built directly in Portuguese)

### Why Rule-Based Rather Than ML?
1. Interpretability — every classification decision can be traced to specific keywords
2. No training data dependency — the 300 labeled samples are used for validation, not training
3. Defensible in interview — can explain every classification decision
4. Performance sufficient — 84.5% accuracy meets project targets

---

## 5. Validation Methodology

### Ground Truth Construction
- 300 reviews hand-labeled by project author
- Stratified across 6 sampling strata:
  - S1: 50 one-star reviews
  - S2: 50 two-star reviews
  - S3: 50 reviews containing damage keywords
  - S4: 50 reviews containing remorse keywords
  - S5: 50 reviews containing mismatch keywords
  - S6: 50 random baseline reviews
- Labels reviewed and finalized by project author after multiple passes

### Validation Process
Labeled validation set joined to classifier output on `review_id`. Precision, recall, F1, and confusion matrix computed using scikit-learn.

### Results
- Overall accuracy: **84.5%**
- TRANSIT_DAMAGE precision: **94%** (target: ≥85%) ✅
- WRONG_ITEM precision: **92%** ✅
- Overall accuracy target: **≥75%** → Achieved **84.5%** ✅

---

## 6. Attribution Analysis

### Time Cohort
Orders binned by `order_purchase_timestamp` into quarterly periods (2016Q3 through 2018Q3).

### Baseline Selection
2017Q3 selected as baseline — empirically the lowest return rate in the dataset (10.2%). This is the trough before the spike, not an arbitrary choice.

### Peak Selection
2018Q1 selected as peak — empirically the highest return rate (16.5%).

### Attribution Waterfall
For each cause class, contribution to the rise is computed as:
```
contribution_pp = return_rate_2018Q1(class) - return_rate_2017Q3(class)
```
Shares are normalized to sum to the total 6.3pp rise.

---

## 7. Hotspot Detection

### Definition
A hotspot is a SKU × Carrier × Geography combination where:
- Total orders ≥ 8 (minimum volume for statistical meaning)
- Return rate ≥ 50% (at least 5x the baseline)
- Assigned class ≠ NO_RETURN_SIGNAL (must have a classifiable cause)

### Synthetic Dimensions
- **Carrier:** Seller IDs deterministically hashed to 5 carriers (A–E) via `seller_id MOD 5`
- **Geography Tier:** Seller state mapped to Indian Tier 1/2/3:
  - Tier 1: SP, RJ, MG (analogous to Mumbai, Delhi, Bangalore)
  - Tier 2: RS, PR, SC, BA, GO
  - Tier 3: All other states

---

## 8. Intervention ROI Model

### Framework
Four interventions modeled with Low/Base/High scenarios:
- Base case: central estimate from cited benchmark
- Low: 60% of base
- High: 140% of base

### Benchmark Sources
| Intervention | Source |
|---|---|
| Fulfillment Process Fix | APQC Operations Benchmarking 2023 |
| Packaging Redesign | Sealed Air Packaging ROI Study 2022 |
| Carrier SLA Renegotiation | CSCMP Annual Report 2023 |
| Quality Investigation | iQMS Quality Cost Benchmark 2023 |

All benchmarks documented in `assumption_log.md` and Tab 9 of Excel workbook.
