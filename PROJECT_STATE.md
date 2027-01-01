# Customer Support Intelligence System
## Project State

**Last Updated:** January 1, 2027  
**Current Milestone:** Candidate modelling dataset generated; sampling and split pending  
**Overall Status:** In Progress

---

## 1. Current Project Status

The project uses the CFPB Consumer Complaint Database (August 11, 2026 snapshot). The raw source contains 17,021,062 rows and remains local; raw and processed complaint data are not committed to Git.

Product is the primary prediction target. The historical credit-reporting Product label is harmonized to the revised credit-reporting label, while the original Product value is preserved in `product_original`. Issue is retained as metadata, not currently used as a second classifier target.

The preparation script was run locally against the actual source CSV. The supplied preparation metadata reports 2,861,122 usable narrative-bearing records in the 2022-01-01 to 2025-12-31 modelling window. The candidate modelling dataset and its class-distribution/metadata outputs were generated locally.

**Not yet complete:** The planned approximately 300,000-record stratified sample has not been drawn. Train/validation/test proportions and seed have not been finalized, and no split or model training has occurred. Do not describe the overall modelling-data preparation workflow as complete.

## 2. Milestone Tracking

| Milestone | Status |
|---|---|
| Project definition and scope finalization | Completed |
| GitHub repository and initial structure | Completed |
| Foundational project documentation | Completed |
| Dataset acquisition and archive verification | Completed |
| Initial population and year-wise target EDA | Completed |
| Product target decision | Completed |
| Product label harmonization decision | Completed — original label retained |
| Issue decision | Retained as metadata; no Issue classifier currently |
| Modelling preparation script | Implemented and run against actual source |
| Candidate 2022–2025 dataset generation | Completed locally; metadata/counts supplied and reconciled |
| Approximately 300k stratified sample | Pending |
| Train/validation/test split | Pending |
| 2026 monthly distribution investigation | Pending, narrowly scoped |
| TF-IDF and baseline model training | Pending |
| Model evaluation | Pending |
| PostgreSQL setup and data loading | Pending |
| Analytical SQL queries | Pending |
| FastAPI development | Pending |
| Streamlit dashboard | Pending |
| System integration and testing | Pending |
| Deployment and final documentation | Pending |

## 3. Dataset and Actual Preparation Results

- Source: CFPB Consumer Complaint Database, August 11, 2026 snapshot from the previously checksum-verified third-party mirror.
- Raw CSV: `data/raw/cfpb_snapshot_2026-08-11/complaints.csv` in the user's WSL environment.
- Raw rows scanned: 17,021,062.
- Modelling date range: 2022-01-01 through 2025-12-31 inclusive.
- Rows within date range: 10,269,540.
- Empty narratives within date range with Product: 7,408,418.
- Missing Product within date range: 0.
- Usable candidate rows: 2,861,122.
- Original Product classes: 14.
- Harmonized Product classes: 13.

Counts reconcile:
- 6,751,522 rows are outside the modelling date range; 6,751,522 + 10,269,540 = 17,021,062.
- 10,269,540 in-range rows less 7,408,418 empty narratives = 2,861,122 usable rows.
- Harmonized Product class counts sum to 2,861,122.

Largest harmonized classes:
- Credit reporting or other personal consumer reports: 2,126,072 (~74.3%).
- Debt collection: 237,888 (~8.3%).
- Checking or savings account: 126,981 (~4.4%).
- Money transfer, virtual currency, or money service: 91,458 (~3.2%).
- Credit card: 89,873 (~3.1%).

Local outputs reported by `preparation_metadata.json`:
- `data/processed/cfpb_product_modelling_dataset.csv.gz`
- `data/processed/product_class_distribution.csv`
- `data/processed/product_original_class_distribution.csv`
- `data/processed/preparation_metadata.json`

The candidate dataset preserves original narrative text; `strip()` is used only to identify empty narratives. No substantive text cleaning, sampling, resampling or splitting has been performed.

## 4. Target Decisions and Rationale

### Product — primary target

Product is the target because the project classifies complaint narratives into financial-product categories.

### Product label harmonization

Map `Credit reporting, credit repair services, or other personal consumer reports` to `Credit reporting or other personal consumer reports` in the harmonized `product` target. Preserve the original source label in `product_original`.

This follows the CFPB taxonomy revision: credit repair services moved to the new Product `Debt or credit management`, while other sub-products/issues remained under the revised credit-reporting Product. Historical records preserve the original Product/Issue choices made at submission. The mapping is a high-level harmonization, not a claim of perfect historical semantic equivalence.

No other Product labels are merged or removed. Issue is retained as metadata only.

### Class imbalance

The largest class accounts for approximately 74.3% of the 2,861,122-row candidate dataset; Debt collection accounts for approximately 8.3%. This is substantial imbalance but not, by itself, a reason to reject the dataset.

Model evaluation must include macro F1, weighted F1, per-class precision/recall and a confusion matrix, alongside accuracy and a majority-class baseline. Class weighting may be tested during modelling. Do not remove rare classes or rebalance the candidate population without evidence and explicit approval.

### 2026 distribution shift

The 2026 Product distribution is sharply different from 2022–2025. Checking original Product labels confirmed that the shift is not caused by the credit-reporting label merge. Its cause is unknown; do not assert that CFPB processing changed.

**Current decision:** Exclude 2026-01-01 through 2026-08-11 from the initial modelling dataset as a provisional conservative choice. Raw data remains unchanged. A narrowly scoped monthly Product distribution check, with all complaints versus narrative-bearing complaints if possible, remains pending. Revisit the exclusion only if evidence warrants it.

### Initial split strategy

Product shares for the major classes were broadly similar across 2022–2025. This supports an initial random stratified split; it does not prove that narrative language or feature distributions are temporally stable. The exact proportions and seed have not yet been decided.

## 5. Code and Documentation

- `src/data/analyze_targets.py`: streaming target analysis and related summaries/visuals.
- `src/data/prepare_modelling_data.py`: two-pass streaming candidate dataset preparation; harmonizes Product, preserves original Product, retains Issue, and does not sample or split.
- `HANDOFF.md`: detailed decisions, actual results, limitations and execution handoff.
- `README_EXECUTION.md`: local execution instructions.
- `reports/eda/target_decision.md`: earlier target suitability discussion; its no-merge recommendation for the two credit-reporting labels is superseded by the later CFPB-taxonomy-based decision.
- `docs/DECISION_LOG.md`: permanent, append-only record of engineering decisions, evidence, alternatives, rationale, status and limitations.

Generated analysis outputs under `reports/figures/` are currently untracked/local. They have not been added to Git. Raw and processed complaint data remain local and should not be committed.

## 6. Next Work

1. Finalize the approximately 300,000-record random stratified sampling approach using harmonized Product.
2. Decide and document train/validation/test proportions and random seed.
3. Implement and run sampling and splitting; verify total counts and per-class representation.
4. Conduct the limited 2026 monthly distribution check without allowing it to delay the main NLP/model work.
5. Start TF-IDF with baseline Logistic Regression and Linear SVM.
6. Evaluate with class-aware metrics and inspect errors before making claims about model quality.

---

**State principle:** Distinguish code implementation, synthetic tests, actual local data generation, sampling/splitting, model training and model evaluation. Only claim completion at the stage supported by verified results.


## 7. Permanent Engineering Decision Record

`docs/DECISION_LOG.md` is the durable record of why consequential engineering choices were made. It contains the evidence, alternatives, reasoning, decision and limitations for dataset/target selection, Issue scope, Product label harmonization, class imbalance and evaluation, date-window selection, the 2026 distribution shift, text preparation, streaming implementation, and the pending sample/split plan.

This file is append-only in practice: do not replace it when creating a new execution handoff. If a decision changes, add a new dated entry that explicitly supersedes the previous decision while preserving the history. `PROJECT_STATE.md` remains the concise current snapshot; `HANDOFF.md` remains replaceable execution context.
