# Customer Support Intelligence System
## Project State

**Last Updated:** January 1, 2027  
**Current Milestone:** Dataset acquisition and initial EDA  
**Overall Status:** In Progress

---

## 1. Current Project Status

The project scope and architecture are defined. The initial repository is established, and the selected CFPB dataset snapshot has been acquired, verified against the mirror's published checksum, and inspected.

Initial population and year-wise label EDA have been completed for the agreed date range. No database, modelling, API, dashboard, or deployment implementation has started.

## 2. Milestone Tracking

| Milestone | Status |
|---|---|
| Project definition and scope finalization | Completed |
| GitHub repository and initial structure | Completed |
| Foundational project documentation | Completed |
| Dataset acquisition and archive verification | Completed |
| Initial population and year-wise label EDA | Completed |
| Target taxonomy suitability and final label mapping | In Progress |
| Data cleaning and modelling-dataset preparation | Pending |
| PostgreSQL setup and data loading | Pending |
| Analytical SQL queries | Pending |
| Machine learning implementation | Pending |
| Model evaluation | Pending |
| FastAPI development | Pending |
| Streamlit dashboard | Pending |
| System integration and testing | Pending |
| Deployment and final documentation | Pending |

## 3. Repository Information

**GitHub Repository:**  
https://github.com/tarun30t/customer-support-intelligence-system

**Local Development Environment:**
- Windows with WSL
- Visual Studio Code
- Python 3.11
- Git

GitHub is the source of truth. Raw data and generated model artifacts are excluded from version control.

## 4. Dataset and EDA Status

- Dataset: CFPB Consumer Complaint Database.
- Snapshot date: August 11, 2026.
- Source used: third-party Hugging Face mirror claiming to mirror the CFPB bulk export. It is not an official CFPB-hosted historical snapshot.
- Snapshot records: 17,021,062.
- Eligible date range: January 1, 2022 through August 11, 2026, inclusive.
- Eligible complaints: 14,608,202.
- Eligible complaints with narratives: 2,966,449.
- Narrative availability: 20.31%.
- ZIP checksum matched the checksum published by the mirror; archive integrity test passed.
- Actual CSV headers and sample records were inspected.
- Streaming Python CSV scans were used after Pandas-based scans were OOM-killed in the available WSL memory.

The initial findings are documented in `reports/eda/eda_findings.md`.

## 5. Target Assessment

- `Product` remains the primary prediction target.
- `Issue` remains a possible secondary target, subject to suitability assessment.
- Original Product and Issue labels are preserved.
- Two credit-reporting Product labels appear to reflect a historical taxonomy transition. If combined, they account for 2,130,346 narrative-bearing records (approximately 71.8% of the narrative-bearing population). This merge is a hypothesis only and has not been finalised.
- Other Product label variants also appear across different years and require consideration before defining canonical labels.
- Issue's largest narrative-bearing class accounts for approximately 34.2%; its three largest classes together account for approximately 67.0%.
- No class weighting, oversampling, label consolidation, or rare-class exclusion decisions have been made.

## 6. Approved Technical Decisions

1. CFPB Consumer Complaint Database as the dataset.
2. `Product` as the primary prediction target.
3. `Issue` as a secondary target, conditional on suitability.
4. PostgreSQL as the relational database.
5. TF-IDF for text representation.
6. Logistic Regression and Linear SVM for classification.
7. FastAPI for backend development.
8. Streamlit and Plotly for the dashboard.
9. GitHub as the authoritative source of truth.
10. Every scope change requires explicit approval.

## 7. Current Implementation Status

| Component | Status | Notes |
|---|---|---|
| Dataset acquisition | Completed | August 11, 2026 snapshot acquired and checksum checked |
| Initial data inspection and EDA | Completed | Population and year-wise label distributions reviewed |
| Final target taxonomy mapping | In Progress | Historical Product label transitions need assessment |
| Data preprocessing | Pending | Awaiting target and sampling decisions |
| Database | Pending | PostgreSQL not configured |
| SQL analytics | Pending | Not implemented |
| ML models | Pending | Not implemented |
| Model evaluation | Pending | No model results available |
| FastAPI | Pending | Not implemented |
| Streamlit | Pending | Not implemented |
| Deployment | Pending | Not started |

## 8. Known Issues and Open Questions

- The historical mirror's provenance is based on its dataset-card claims and checksum; the checksum verifies file integrity against the published digest, not independent provenance.
- Narrative availability is limited to 20.31% of eligible complaints.
- Historical Product taxonomy transitions need careful treatment. Similar-looking labels must not be merged without a defensible basis.
- The eventual modelling sample size and sampling strategy have not been finalised.

## 9. Next Work

Continue the dataset suitability assessment, focusing on Product label history and narrative-bearing class representation. Preserve original labels and avoid committing to a canonical merge until justified. The master chat controls sequencing and any scope changes.

---

**State principle:** Record verified results separately from hypotheses and planned work. Never mark a discussed decision as final or implementation as complete without verification.
