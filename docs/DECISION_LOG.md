# Customer Support Intelligence System
## Permanent Engineering Decision Log

**Purpose:** Preserve the reasoning, evidence, alternatives, decisions and limitations behind consequential engineering choices.  
**Status:** Living record — append new entries; do not replace or rewrite historical decisions.  
**Source of truth:** GitHub `main`.  
**Last updated:** January 1, 2027.

---

## How to maintain this log

- Append a new dated entry for each consequential decision. Do not erase earlier entries.
- If a decision changes, add a new entry that explicitly supersedes the earlier one. Keep the earlier entry for history.
- Distinguish observed evidence from interpretation, assumptions and unresolved hypotheses.
- Record the exact status: proposed, approved, implemented, locally verified, or pending.
- Small implementation details belong in code/reviews unless they materially affect architecture, reproducibility, data validity or model interpretation.
- Execution handoffs may be replaced. This file is the durable record of why decisions were made.

## Decision index

| ID | Topic | Current outcome |
|---|---|---|
| D-001 | Dataset and prediction target | CFPB complaints; Product is primary |
| D-002 | Issue target | Retain as metadata; no second classifier yet |
| D-003 | Credit-reporting Product taxonomy | Harmonize the two historical labels; preserve original |
| D-004 | Class imbalance and evaluation | Keep natural class distribution; evaluate with class-aware metrics |
| D-005 | Modelling date window | Use 2022-01-01 to 2025-12-31 initially |
| D-006 | 2026 distribution shift | Exclude 2026 provisionally; limited investigation remains |
| D-007 | Text preparation | Preserve original narrative; only test emptiness during dataset preparation |
| D-008 | Data preparation implementation | Two-pass streaming CSV processing |
| D-009 | Sampling and split | Approximately 300k stratified sample; split design still pending |

---

## D-001 — Dataset and primary prediction target

**Status:** Approved; dataset preparation executed locally.

### Question
Which dataset and target should anchor the portfolio project?

### Evidence
- The CFPB Consumer Complaint Database provides real consumer complaint narratives and structured Product/Issue labels.
- The August 11, 2026 snapshot contains 17,021,062 rows.
- In the initial audited period, 2,966,449 complaints had both a non-empty narrative and Product label (20.31% of the 14,608,202 complaints in the eligible date window).
- The archive checksum was checked against the mirror's published checksum, and archive integrity was checked with `unzip -t`.
- The source is a third-party Hugging Face mirror of CFPB data, not an official CFPB-hosted historical snapshot.

### Alternatives considered
- Use Product as the primary classification target.
- Use Issue as the primary target.
- Attempt both Product and Issue classifiers in the initial pipeline.

### Reasoning
Product maps naturally to a useful high-level question: which financial product is the complaint about? Issue is more granular and has a long tail. The prior audit showed an Issue majority class of approximately 34.2% and top three classes around 67.0%, while Product has a very concentrated credit-reporting category under the later-approved harmonization. Building two classifiers immediately would add scope before the first pipeline is validated.

### Decision
Use Product as the primary prediction target. Keep Issue as metadata in the prepared dataset; do not build an Issue classifier in the initial pipeline.

### Limitations
The model will apply only to complaints with narratives and usable Product labels, not to all CFPB complaints. Narrative-bearing complaints are a subset of the source population and may not be representative of complaints without narratives.

---

## D-002 — Issue retained as metadata, not a second classifier

**Status:** Approved for the initial pipeline; can be revisited with evidence and explicit scope approval.

### Question
Should Issue be a second prediction target?

### Evidence
The initial audit found the largest Issue class at approximately 34.2% of narrative-bearing complaints and the top three at approximately 67.0%. However, the full tail counts and split-feasibility details were not available in the committed summary at the time of the decision.

### Alternatives considered
- Add an Issue classifier alongside Product immediately.
- Drop Issue entirely.
- Preserve Issue as metadata and defer a second classifier.

### Reasoning
Issue is useful for later analytics and error analysis, but its long-tail suitability had not been fully assessed. Preserving it costs little and avoids prematurely expanding the modelling scope.

### Decision
Retain Issue as metadata. Do not include an Issue classifier in the first modelling pipeline.

### Limitations
This is a scope decision, not a claim that Issue is inherently unsuitable. Reconsider only if later analysis demonstrates value and the user approves the scope change.

---

## D-003 — Harmonize the two historical credit-reporting Product labels

**Status:** Approved and implemented in the candidate dataset preparation.

### Question
Should the two credit-reporting Product labels be treated as separate classes or harmonized?

### Evidence
The initial narrative-bearing counts across the 2022–August 11, 2026 audit were:
- `Credit reporting or other personal consumer reports`: 1,671,759.
- `Credit reporting, credit repair services, or other personal consumer reports`: 458,587.
- Combined: 2,130,346, approximately 71.8% of 2,966,449 narrative-bearing complaints.

The labels overlap in 2023 and appear in succession, which initially suggested a taxonomy transition but did not by itself prove equivalence.

The CFPB taxonomy revision documentation explains that Credit repair services moved to a new Product, `Debt or credit management`, while other sub-products/issues remained under the revised credit-reporting Product. Historical complaints preserve the Product/Issue values selected at submission.

### Alternatives considered
- Keep both historical labels separate.
- Merge the two labels into a harmonized high-level credit-reporting target.
- Attempt a more detailed historical remapping using sub-product/issue values.

### Reasoning
Keeping the labels separate would make the classifier distinguish historical taxonomy versions even though the CFPB documented a taxonomy revision. The official description supports a high-level harmonization. However, because the old label included credit repair services, it would be inaccurate to claim perfect semantic identity for every historical row. A full sub-product remapping would add complexity and was not needed for the current high-level target.

### Decision
Map `Credit reporting, credit repair services, or other personal consumer reports` to `Credit reporting or other personal consumer reports` in the harmonized `product` target. Preserve the original Product value in `product_original`. Do not merge other Product variants.

### Historical decision note
The earlier target analysis document proposed retaining both labels separately because the apparent transition did not establish semantic equivalence. That was the earlier position. This entry records the later decision after reviewing the CFPB taxonomy documentation and supersedes the no-merge position for these two labels only.

### Limitations
This is a documented high-level harmonization, not proof that all historical sub-products are identical. Keeping `product_original` provides traceability and allows later auditing.

---

## D-004 — Retain the natural class distribution and use class-aware evaluation

**Status:** Approved evaluation principle; model experiments pending.

### Question
Does the class imbalance make the dataset unsuitable, and should the dataset be balanced before modelling?

### Evidence
In the actual 2022–2025 candidate dataset:
- Total usable rows: 2,861,122.
- Harmonized credit-reporting class: 2,126,072 (~74.3%).
- Debt collection: 237,888 (~8.3%).
- Checking or savings account: 126,981 (~4.4%).
- Money transfer, virtual currency, or money service: 91,458 (~3.2%).
- Credit card: 89,873 (~3.1%).

### Alternatives considered
- Reject the dataset due to imbalance.
- Remove low-frequency classes.
- Balance the full candidate dataset before splitting.
- Keep the natural distribution and assess models with class-aware metrics; optionally test class weighting during model training.

### Reasoning
Imbalance is a property of the real complaint population and does not by itself show that narrative classification is impossible. Removing rare classes would reduce coverage and change the task. Balancing before splitting could also distort evaluation. The key question is whether the model learns useful signal across classes and outperforms a trivial baseline.

### Decision
Keep all current Product classes and the natural distribution in the candidate dataset. Do not silently remove or resample classes during preparation. During modelling, compare against a majority-class baseline and report accuracy alongside macro F1, weighted F1, per-class precision/recall and a confusion matrix. Class weighting may be evaluated as a model option.

### Limitations
No model has been trained. There is no known accuracy, F1 score or demonstrated class-wise performance yet. Some low-frequency classes may be difficult to estimate reliably and must be assessed after sampling and splitting.

---

## D-005 — Initial modelling date window: 2022–2025

**Status:** Approved and implemented in preparation script; actual candidate dataset generated.

### Question
What date window should be used for the first modelling dataset?

### Evidence
The 2022–2025 year-wise Product shares were broadly similar for major categories. Credit reporting shares were 69.35% (2022), 71.55% (2023), 77.44% (2024) and 74.69% (2025); debt collection shares were 9.30%, 7.31%, 8.63% and 8.23%, respectively.

The partial 2026 period showed a markedly different Product distribution.

### Alternatives considered
- Include all available records through August 11, 2026.
- Restrict the initial model to the four complete years 2022–2025 and investigate 2026 separately.

### Reasoning
The four complete years have broadly comparable major-class mixes. The partial 2026 period has a substantial distribution shift whose cause is unknown. Excluding it temporarily avoids mixing an unexplained change into the first model evaluation.

### Decision
Use 2022-01-01 through 2025-12-31 inclusive for the initial modelling candidate dataset. Leave the raw source unchanged.

### Limitations
Broadly similar class proportions do not prove temporal stability in narrative wording, vocabulary or other features. The decision is provisional pending the limited 2026 investigation.

---

## D-006 — Treat the 2026 Product shift as unexplained; exclude provisionally

**Status:** Provisional exclusion implemented; investigation pending.

### Question
Should 2026 records be included despite their different Product distribution?

### Evidence
For 2026-01-01 through 2026-08-11, the narrative-bearing Product mix was markedly different from 2022–2025. Debt collection represented approximately 33.69%, checking/savings 17.47%, credit card 16.92%, while credit reporting was approximately 4.06%. Inspection of original Product labels confirmed the shift was not an artefact of merging the two credit-reporting labels.

### Alternatives considered
- Include 2026 without further investigation.
- Exclude 2026 provisionally from initial modelling.
- Assert that a CFPB processing/collection change caused the shift.

### Reasoning
The data demonstrates a distribution difference, not its cause. It could reflect a genuine change in complaint composition or differences in data coverage/collection. Claiming a specific cause would exceed the evidence. For the first model, a conservative temporary exclusion is easier to explain than treating the unexplained partial-year distribution as comparable.

### Decision
Exclude records dated 2026-01-01 through 2026-08-11 from the initial modelling dataset. Do not delete or alter the raw records and do not claim that CFPB processing changed.

### Follow-up
Keep the investigation narrow:
1. Calculate monthly Product counts and shares for 2026.
2. If source fields permit, compare all complaints with narrative-bearing complaints by month.
3. Determine whether the shift is abrupt and/or specific to narrative availability.
4. Revisit the exclusion only if this evidence gives a reason to do so.

### Limitations
The cause remains unknown. The decision is provisional, not a conclusion about CFPB data collection.

---

## D-007 — Preserve narrative text during dataset preparation

**Status:** Approved and implemented for candidate dataset generation.

### Question
How much text normalization should happen before modelling?

### Evidence
A small manual sample of 20 narratives showed generally informative complaint descriptions, with some masked entities such as `XXXX`, formal/legal wording, punctuation, casing and whitespace variation. This was a sanity check, not a statistically representative text-quality study.

### Alternatives considered
- Apply aggressive cleaning (stop-word removal, stemming/lemmatization, punctuation and number removal).
- Apply moderate normalization (lowercase, whitespace cleanup, optional URL/HTML removal).
- Preserve the raw narrative and let the TF-IDF vectorizer handle appropriate token normalization later.

### Reasoning
Aggressive preprocessing can remove useful complaint context, negation, numbers or masked-entity patterns. The small sample did not justify complex cleaning. Preserving the original text keeps options open and separates data preparation from vectorizer configuration.

### Decision
Preserve the original narrative in the candidate dataset. Use `strip()` only to identify empty narratives. Do not lowercase, remove stop words, stem, lemmatize or remove punctuation/numbers at the preparation stage. Any further normalization should be implemented and evaluated as part of the modelling pipeline.

### Limitations
The 20-row inspection is only a basic sanity check. HTML/URL prevalence and broader text quality have not been comprehensively measured.

---

## D-008 — Use two-pass streaming CSV preparation

**Status:** Implemented and run against the actual source.

### Question
How should the large source CSV be processed without excessive memory use?

### Evidence
The source snapshot contains 17,021,062 rows. Loading the complete CSV into Pandas would create unnecessary memory pressure and make the preparation less practical on the user's local environment.

### Alternatives considered
- Load the full CSV into Pandas and filter in memory.
- Use a streaming/two-pass CSV process to count labels and then write eligible rows and metadata.

### Reasoning
A streaming approach handles the large file with bounded memory and supports reproducible row-count checks. Two passes allow class counts and output generation without holding the full dataset in memory.

### Decision
Use two-pass streaming CSV processing in `src/data/prepare_modelling_data.py`. The script filters by date, non-empty Product and non-empty narrative; writes harmonized `product`, preserves `product_original`, retains Issue metadata and checks that the second-pass written count matches the first-pass usable count. It does not sample or split.

### Actual result
The user ran the script locally. The supplied metadata reports:
- Raw rows scanned: 17,021,062.
- Rows in the 2022–2025 date window: 10,269,540.
- Empty narratives within that window with Product: 7,408,418.
- Missing Product within that window: 0.
- Usable candidate rows: 2,861,122.
- Original Product classes: 14; harmonized classes: 13.
The counts reconcile. Candidate data and summary outputs were generated locally.

### Limitations
The data files remain local and are not committed. Results are based on the user's supplied preparation metadata; the raw data itself was not transferred into this chat environment.

---

## D-009 — Sample approximately 300,000 records and defer split details

**Status:** Sampling approach agreed in principle; implementation and split configuration pending.

### Question
Should the full 2.86-million-row candidate dataset be used directly for initial model development?

### Evidence
The candidate dataset contains 2,861,122 usable rows and 13 harmonized Product classes, with a highly concentrated majority class and a long tail. Earlier planning established an approximately 300,000-record development sample to keep initial NLP experimentation practical.

### Alternatives considered
- Train directly on all 2.86 million rows.
- Draw an approximately 300,000-row stratified sample by harmonized Product for initial development.

### Reasoning
The full candidate population should be retained as the source for reproducibility and future scaling. A smaller stratified sample makes initial TF-IDF and baseline model experiments more manageable while preserving representation of each Product class.

### Decision
Keep the 2,861,122-row candidate dataset. The next step is to draw approximately 300,000 records using random stratified sampling by harmonized Product. Then create train/validation/test partitions from that sample.

### Still undecided
The exact split proportions, random seed and implementation details have not yet been approved. Do not claim that the sample or partitions already exist. Check rare-class representation and feasibility before training.

---

## Current implementation state (January 1, 2027)

- Candidate dataset generation for 2022–2025: run locally; metadata and counts supplied and reconciled.
- Candidate dataset size: 2,861,122.
- Product target: harmonized 13 classes; original Product preserved.
- Narrative text: preserved.
- Approximately 300,000-row stratified sample: pending.
- Train/validation/test split: pending; proportions and seed not finalized.
- 2026 monthly investigation: pending.
- TF-IDF and model training: not started.
- Model performance: not measured.

## References within this repository

- `reports/eda/eda_findings.md` — initial population and target audit.
- `reports/eda/target_decision.md` — earlier target suitability discussion; its no-merge recommendation for the two credit-reporting labels is superseded by D-003.
- `src/data/prepare_modelling_data.py` — current preparation implementation.
- `HANDOFF.md` — replaceable execution handover.
- `PROJECT_STATE.md` — concise current project snapshot.

