# Customer Support Intelligence System
## Project State

**Last Updated:** January 1, 2027  
**Current Milestone:** Target finalization and modelling dataset preparation  
**Overall Status:** In Progress — actual source-data execution blocked in Execution Chat 03

---

## 1. Current Project Status

The approved CFPB August 11, 2026 snapshot was acquired and its initial population/year-wise EDA was completed in the preceding execution. Execution Chat 03 reviewed the project specification, previous state, handoff and EDA findings from GitHub.

The target decision is: Product remains primary; no Product labels are merged; Issue remains a possible secondary target and is retained as metadata pending final suitability review. Reproducible scripts for target analysis and modelling dataset preparation have been added and smoke-tested on a synthetic fixture.

**Execution limitation:** The supplied local path `/home/tarun/projects/customer-support-intelligence-system` and raw `complaints.csv` were unavailable in the Execution Chat 03 environment. The scripts have not been run against the actual CFPB CSV. Therefore actual CFPB visuals, final modelling data, class distributions and train/test dimensions have not yet been generated or verified.

## 2. Milestone Tracking

| Milestone | Status |
|---|---|
| Project definition and scope finalization | Completed |
| GitHub repository and initial structure | Completed |
| Foundational project documentation | Completed |
| Dataset acquisition and archive verification | Completed |
| Initial population and year-wise label EDA | Completed |
| Product target decision | Completed — original labels retained |
| Issue suitability decision | In Progress — conditional; full tail metrics pending |
| Target analysis scripts | Completed — synthetic smoke test only |
| Actual target visuals from CFPB CSV | Pending — must run locally |
| Modelling preparation script | Completed — synthetic smoke test only |
| Actual modelling dataset and stratified split | Pending — must run locally |
| PostgreSQL setup and data loading | Pending |
| Analytical SQL queries | Pending |
| Machine learning implementation | Pending |
| Model evaluation | Pending |
| FastAPI development | Pending |
| Streamlit dashboard | Pending |
| System integration and testing | Pending |
| Deployment and final documentation | Pending |

## 3. Dataset and Prior Verified Findings

- Dataset: CFPB Consumer Complaint Database, August 11, 2026 snapshot from a third-party Hugging Face mirror.
- Eligible period: January 1, 2022 through August 11, 2026, inclusive.
- Prior verified snapshot counts: 17,021,062 total; 14,608,202 eligible; 2,966,449 eligible complaints with narratives (20.31%).
- Prior narrative-bearing Product counts for the two leading credit-reporting labels: 1,671,759 and 458,587; combined 2,130,346 (approximately 71.8%).
- Prior Issue concentration: largest class approximately 34.2%; top three approximately 67.0%.
- The raw dataset remains local and must not be committed.
- Prior results are retained as Execution 02 measurements; Execution 03 did not re-run them against the source file.

## 4. Target Decisions

### Product — primary target

Retain Product as the primary prediction target. Do not merge the two dominant credit-reporting labels. Their temporal sequence and 2023 overlap suggest a taxonomy transition but do not establish semantic equivalence. Other historical Product variants also exist. Preserve all original Product strings. Do not consolidate, drop rare classes, reweight or oversample at preparation time.

### Issue — conditional secondary target

Retain Issue in the prepared dataset as auxiliary metadata only. Do not include an Issue classifier in the first modelling pipeline yet. Prior concentration is lower than the merged two-label Product view, but complete Issue tail metrics are not present in the previous committed summary. Revisit only after running `src/data/analyze_targets.py` on the exact CSV. Issue is conditional, not rejected.

Detailed reasoning: `reports/eda/target_decision.md`.

## 5. Added Preparation Code

- `src/data/analyze_targets.py`: streams the source CSV and writes a JSON summary plus Product distribution, separate comparison of the two leading Product classes, full Issue distribution figure; the JSON also includes Issue class-tail statistics.
- `src/data/prepare_modelling_data.py`: streams the raw CSV, filters eligible records with non-empty narratives and Product labels, performs conservative text cleanup, retains original Product and Issue labels, and generates a deterministic 80/20 stratified split with seed 42 where feasible.
- `README_EXECUTION.md`: local execution instructions.
- `reports/eda/target_decision.md`: concise target decision rationale.

Text cleanup replaces BOM/NUL artefacts, collapses whitespace and trims. Case, punctuation and wording are preserved. The modelling target is the original Product string; `product_original` is retained for traceability.

Both raw-data passes are streamed. The first pass counts Product classes; the second uses compact per-class NumPy boolean masks to assign the deterministic stratified split and write directly to gzip. The complete raw or usable dataset is never loaded into Pandas.

## 6. Verification and Limitations

- Both scripts passed Python syntax compilation and a synthetic 100-row smoke test.
- Synthetic test generated all three target charts, the compressed modelling dataset and metadata.
- Synthetic split: 100 usable rows, 2 balanced classes, 80 train / 20 test.
- This is code-path validation only and is not CFPB dataset evidence.
- Actual CFPB execution, dimensions, class distribution, exclusions, split feasibility, output integrity and visuals remain unverified because the source CSV was unavailable in this execution environment.

## 7. Exact Next Task

Run the scripts locally in WSL against the extracted August 11, 2026 `complaints.csv`, review the actual target metrics and Issue tail, verify dataset dimensions and the split, then update this state and handoff with measured values. Do not begin TF-IDF or model training until this preparation checkpoint is verified.

---

**State principle:** Code completion, synthetic smoke tests and actual source-data results are distinct statuses. Record CFPB metrics only after a successful local run.
