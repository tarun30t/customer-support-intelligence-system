# Customer Support Intelligence System
## Execution Handoff

**Project:** Customer Support Intelligence System — Ticket Classification and Analytics using NLP, Machine Learning and SQL  
**Current Session:** Execution Chat 03 — Dataset analysis and preparation  
**Last Updated:** January 1, 2027  
**Session Status:** Candidate modelling dataset generated and verified from local preparation metadata; sampling and train/validation/test split remain pending

---

## 1. Project Governance and Scope

- GitHub `main` is the source of truth.
- Do not change project scope or architecture without the user's explicit approval.
- Inspect before acting; propose consequential changes before making them.
- Preserve the distinction between code changes, local data-generation results and verified model results.
- Document the engineering decision trail: question, evidence, alternatives, rationale, decision and limitations.
- Do not commit raw or processed complaint data. Generated figures/analysis outputs under `reports/figures/` are currently local and untracked; do not add them without explicit review and approval.

## 2. Permanent Engineering Decision Record

The permanent, append-only engineering decision history is `docs/DECISION_LOG.md`. It records the questions, evidence, alternatives, reasoning, decisions and limitations for the key project choices. Read it before proposing changes to an existing decision. Do not overwrite or recreate it when starting a new execution chat; append a superseding entry if a decision changes.

Documentation roles:
- `docs/DECISION_LOG.md`: durable reasoning and decision history.
- `PROJECT_STATE.md`: concise current project state and milestone status.
- `HANDOFF.md`: replaceable execution-chat handover.

## 3. Dataset and Source

- Dataset: CFPB Consumer Complaint Database.
- Snapshot: August 11, 2026, obtained from the previously checksum-verified third-party Hugging Face mirror.
- Raw CSV in the user's WSL environment: `data/raw/cfpb_snapshot_2026-08-11/complaints.csv`.
- Snapshot contains 17,021,062 rows.
- The raw dataset remains local and is not committed to Git.

## 4. Target and Dataset Analysis Decisions

### Product is the primary target

Product is the prediction target because the project classifies consumer complaint narratives into financial-product categories. Issue is retained as auxiliary metadata; it is not currently a second classifier target.

### Product label harmonization

The original Product label `Credit reporting, credit repair services, or other personal consumer reports` is mapped to `Credit reporting or other personal consumer reports` for the harmonized target. The original source value is retained in `product_original`.

This follows the documented CFPB taxonomy revision: credit repair services moved to the new Product `Debt or credit management`, while other sub-products/issues remained under the revised credit-reporting Product. Historical records retain the original values selected at submission. The mapping is a deliberate high-level harmonization, not a claim that every historical sub-product was identical.

No other Product labels are merged or removed. Issue is retained as metadata.

### Class imbalance and evaluation

The prepared 2022–2025 candidate dataset contains 2,126,072 records in the harmonized credit-reporting class out of 2,861,122 usable records (approximately 74.3%). Debt collection is next with 237,888 records (approximately 8.3%). This is substantial imbalance, but not by itself a reason to reject the dataset.

Model evaluation must not rely on accuracy alone. Report macro F1, weighted F1, per-class precision/recall and a confusion matrix; compare against a majority-class baseline. Class weighting can be evaluated during modelling. Do not silently remove rare classes or rebalance the candidate dataset during preparation.

### Year-wise distribution and split rationale

For 2022–2025, the leading harmonized Product shares were broadly similar year to year: credit reporting 69.35%, 71.55%, 77.44% and 74.69%, respectively; debt collection 9.30%, 7.31%, 8.63% and 8.23%. This supports an initial random stratified split rather than requiring a chronological split solely because dates are present. It does not establish temporal stability of narrative language or all features.

### 2026 distribution anomaly and temporary exclusion

The 2026 Product distribution differed sharply from 2022–2025. Checking the original Product labels confirmed that the shift was not caused by the credit-reporting label merge. The cause is unknown; possible explanations include a genuine change in complaint composition or a change in data coverage/collection. Do not claim that CFPB processing changed without evidence.

**Decision:** Exclude records dated 2026-01-01 through 2026-08-11 from the initial modelling dataset. This is a provisional, conservative choice while the anomaly remains unexplained. Raw records are unchanged.

**Limited follow-up investigation:** Inspect monthly Product counts and shares for 2026, and compare all complaints with narrative-bearing complaints by month if the source supports it. Use this to assess whether the shift is abrupt and/or specific to narrative availability. Avoid broad additional EDA. Revisit the exclusion only if evidence warrants it.

## 5. Actual Dataset Preparation Results

The user ran `src/data/prepare_modelling_data.py` locally against the source CSV. The supplied `preparation_metadata.json` reports:

| Measurement | Result |
|---|---:|
| Raw rows scanned | 17,021,062 |
| Rows within 2022-01-01 to 2025-12-31 | 10,269,540 |
| Usable rows (date in range, Product present, narrative non-empty) | 2,861,122 |
| Rows outside modelling date range | 6,751,522 |
| Empty narratives within date range with Product | 7,408,418 |
| Missing Product within date range | 0 |
| Original Product classes | 14 |
| Harmonized Product classes | 13 |

The counts reconcile: 6,751,522 + 10,269,540 = 17,021,062; 7,408,418 + 2,861,122 = 10,269,540. The harmonized class counts sum to 2,861,122.

Largest harmonized classes:
- Credit reporting or other personal consumer reports: 2,126,072 (~74.3%).
- Debt collection: 237,888 (~8.3%).
- Checking or savings account: 126,981 (~4.4%).
- Money transfer, virtual currency, or money service: 91,458 (~3.2%).
- Credit card: 89,873 (~3.1%).

The local run reports the following outputs:
- `data/processed/cfpb_product_modelling_dataset.csv.gz`
- `data/processed/product_class_distribution.csv`
- `data/processed/product_original_class_distribution.csv`
- `data/processed/preparation_metadata.json`

The preparation metadata also confirms:
- Modelling date range is 2022-01-01 through 2025-12-31 inclusive.
- Harmonized target is `product`; original Product values are preserved in `product_original`.
- Issue is retained as metadata.
- No substantive text preprocessing was performed. Original narrative text is preserved; `strip()` is used only to identify empty narratives.
- No split has been assigned.

**Important status distinction:** Candidate dataset extraction/filtering has run successfully and its metadata/counts have been supplied and reconciled. Do not describe the full modelling-data preparation workflow as complete: the planned approximately 300,000-record stratified sample and train/validation/test split have not yet been created. No model has been trained or evaluated.

## 6. Current Preparation Script

File: `src/data/prepare_modelling_data.py`

- Two-pass streaming CSV processing; does not load the full source into Pandas.
- Date window: 2022-01-01 through 2025-12-31 inclusive.
- Keeps rows with non-empty Product and non-empty complaint narrative.
- Writes harmonized Product to `product`, preserves source Product as `product_original`, and retains Issue as metadata.
- Preserves narrative text; `strip()` is used only to test emptiness.
- Does not sample, drop classes, apply class weights or create a split.
- Checks that the number of rows written matches the usable-row count from the first pass.

## 7. Sampling and Evaluation Plan — Pending

The current 2,861,122-row file is the candidate population, not the final model-training dataset.

Agreed next modelling-data step:
1. Draw an approximately 300,000-record random stratified sample using the harmonized Product target.
2. Decide and document the train/validation/test proportions and random seed before executing the split.
3. Create stratified train/validation/test partitions from the sampled dataset.
4. Check per-class representation and confirm all partitions are usable, especially for low-frequency classes.
5. Only then begin TF-IDF and baseline Logistic Regression / Linear SVM experiments.

Do not imply that the 300k sample or split already exists. Exact proportions and seed are not yet decided.

## 8. Immediate Next Steps

1. Agree the 300k sampling and train/validation/test split details.
2. Implement and run sampling/splitting; verify counts and class representation.
3. Perform only the narrowly scoped 2026 monthly check when useful, without delaying the main NLP/model work.
4. Begin TF-IDF and baseline models after the sample and partitions are verified.
5. Evaluate using macro F1, weighted F1, per-class metrics and confusion matrix, not accuracy alone.

---

**Documentation principle:** Keep the decision trail and distinguish actual local data results from earlier EDA, synthetic tests, plans and model results. Never claim model performance before running and evaluating the model.
