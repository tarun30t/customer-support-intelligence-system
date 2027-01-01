# Customer Support Intelligence System
## Execution Handoff

**Project:** Customer Support Intelligence System — Ticket Classification and Analytics  
**Current Session:** Execution Chat 03 — Dataset analysis and preparation  
**Last Updated:** January 1, 2027  
**Session Status:** Target analysis completed; 2022–2025 modelling dataset script configured; local dataset generation pending

---

## 1. Project and Working Decisions

- GitHub `main` is the source of truth.
- Do not change project scope or architecture without the user's explicit approval.
- Preserve the distinction between code changes, local data-generation results and verified modelling results.
- The user wants engineering decisions and their rationale documented, not just the final preparation steps. Record observations, alternatives considered, rationale, decisions and limitations as they occur.
- Do not commit raw or processed complaint data.

## 2. Dataset and Source

- Dataset: CFPB Consumer Complaint Database.
- Snapshot: August 11, 2026, obtained from the previously verified third-party Hugging Face mirror.
- Raw CSV (user's WSL environment): `data/raw/cfpb_snapshot_2026-08-11/complaints.csv`.
- Previously verified snapshot counts: 17,021,062 total rows; 14,608,202 rows in the date window January 1, 2022–August 11, 2026; 2,966,449 eligible rows with non-empty narratives and Product.
- Raw and processed data remain local and are ignored by Git.

## 3. Target and Dataset Analysis Decisions

### Product selected as the primary target

Product is retained as the primary prediction target because the project aims to classify consumer complaint narratives into meaningful financial-product categories. Issue remains auxiliary metadata; it is not currently a second classifier target.

### Product label harmonization

The original Product labels:
- `Credit reporting or other personal consumer reports`: 1,671,759 narrative-bearing complaints.
- `Credit reporting, credit repair services, or other personal consumer reports`: 458,587 narrative-bearing complaints.

These are mapped to `Credit reporting or other personal consumer reports` for the harmonized target, giving 2,130,346 combined complaints in the full 2022–August 11, 2026 analysis. The original Product value is retained as `product_original` for traceability. This mapping follows the documented CFPB taxonomy revision; it is a deliberate high-level harmonization, not a claim that every historical sub-product was identical.

No other Product labels are merged or removed at this stage. Issue is retained as metadata.

### Class imbalance

Across the full eligible narrative-bearing population, the harmonized credit-reporting class contains 2,130,346 of 2,966,449 records (approximately 71.8%). This is treated as a real-world modelling challenge, not by itself a reason to reject the dataset. Model evaluation must not rely on accuracy alone; macro F1, weighted F1, per-class precision/recall and a confusion matrix will be considered. Class weighting can be evaluated during modelling rather than altering the dataset during preparation.

### Year-wise distribution and split rationale

Year-wise Product distributions were examined to assess whether the target mix changes materially over time and whether a chronological split is necessary.

For the four complete years, the leading harmonized Product shares were:

| Product | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|
| Credit reporting | 69.35% | 71.55% | 77.44% | 74.69% |
| Debt collection | 9.30% | 7.31% | 8.63% | 8.23% |
| Checking/savings | 5.35% | 5.75% | 3.62% | 4.21% |
| Credit-card-related categories combined | 6.38% | 7.01% | 4.35% | 3.40% |

The dominant class proportions fluctuate but remain broadly similar from 2022 through 2025. This supports an initial random stratified split rather than requiring a chronological split solely because dates are present. It does not prove that narrative language or all feature distributions are temporally stable; this is a limitation to acknowledge.

### 2026 distribution anomaly — investigation pending

The 2026 original-label distribution is also the harmonized distribution for these rows because the two historical credit-reporting labels are not both present in 2026:

| Original Product | Count | Share |
|---|---:|---:|
| Debt collection | 35,486 | 33.69% |
| Checking or savings account | 18,402 | 17.47% |
| Credit card | 17,822 | 16.92% |
| Money transfer, virtual currency, or money service | 8,302 | 7.88% |
| Mortgage | 6,698 | 6.36% |
| Vehicle loan or lease | 5,160 | 4.90% |
| Credit reporting or other personal consumer reports | 4,274 | 4.06% |
| Payday loan, title loan, personal loan, or advance loan | 3,618 | 3.44% |
| Student loan | 3,409 | 3.24% |
| Prepaid card | 1,234 | 1.17% |
| Debt or credit management | 922 | 0.88% |

This is a substantial change relative to 2022–2025. The original-label output confirms that the shift is not caused by the credit-reporting label merge. The cause is not established: possible explanations include a genuine change in complaint composition or a change in data coverage/collection. No claim is made that CFPB processing changed.

**Temporary modelling decision:** Exclude records dated January 1, 2026–August 11, 2026 from the initial modelling dataset. This is a provisional, conservative scope choice while the anomaly remains unexplained. The 2026 records are not deleted from the raw source and can be included later if the investigation supports doing so.

**Follow-up investigation:** Inspect monthly Product counts and shares for 2026, and compare total complaints with narrative-bearing complaints by month (if available from the source) to assess whether the shift is abrupt and/or specific to narrative availability. Do not expand into broad EDA. Revisit the exclusion only if this check provides a reason to do so.

## 4. Current Dataset Preparation Script

Updated `src/data/prepare_modelling_data.py` to use the initial modelling window:

- Start date inclusive: `2022-01-01`.
- End date inclusive: `2025-12-31`.
- Thus, 2026 records are excluded from this initial modelling dataset.
- Input is the extracted CFPB CSV.
- Two-pass streaming CSV processing; the full dataset is not loaded into Pandas.
- Eligibility: date in the selected window, non-empty Product, and non-empty complaint narrative.
- Narrative text is preserved as supplied. `strip()` is used to test whether the narrative is empty; no substantive NLP cleaning is applied at this stage.
- Harmonized Product is written to `product`; source Product is retained in `product_original`.
- Issue is retained as metadata.
- No resampling, class dropping, class weighting or train/test split is performed during preparation.
- The script checks that the number of rows written in pass two matches the usable-row count from pass one.

Expected outputs under `data/processed/`:
- `cfpb_product_modelling_dataset.csv.gz`
- `product_class_distribution.csv`
- `product_original_class_distribution.csv`
- `preparation_metadata.json`

The prior analysis indicates approximately 2,861,122 eligible narrative-bearing records in 2022–2025 (2,966,449 total less 105,327 in 2026). Treat this as an expected cross-check, not as a substitute for the preparation script's actual output. The local run must verify exact row count, exclusions and class counts.

## 5. Exact Local Execution

From the repository root in WSL:

```bash
git pull origin main

python src/data/prepare_modelling_data.py \
  --input data/raw/cfpb_snapshot_2026-08-11/complaints.csv \
  --output-dir data/processed
```

After execution, verify:
1. The script completes without error and the two-pass row-count check passes.
2. `preparation_metadata.json` reports the 2022-01-01 through 2025-12-31 modelling period.
3. The usable row count is consistent with the prior 2,861,122 estimate.
4. Harmonized and original Product counts sum to the usable row count.
5. `product_original` preserves the original source labels and `product` contains the intended harmonized labels.
6. No 2026 dates appear in the prepared file.

Do not claim that the prepared dataset has been generated or verified until this local execution succeeds.

## 6. Next Steps

1. Run the preparation script locally and share its metadata/output summary.
2. Verify the dataset and record actual results.
3. Then implement the agreed random stratified train/validation/test split, choosing proportions and a seed explicitly and documenting the rationale. Do not silently add a split to the preparation script.
4. Update `PROJECT_STATE.md` after the actual dataset-generation results are available.
5. Begin TF-IDF and baseline Logistic Regression / Linear SVM only after the prepared dataset and split are verified.

---

**Documentation principle:** Preserve the engineering decision trail (question, evidence, alternatives, rationale, decision and limitation) alongside the reproducible preparation procedure. Clearly distinguish prior EDA measurements from results generated by the current local run.
