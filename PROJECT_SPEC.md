# Customer Support Intelligence System
## Project Specification

**Project:** Customer Support Intelligence System — Ticket Classification and Analytics  
**Status:** Approved  
**Version:** 1.0

---

## 1. Project Objective

Build an end-to-end customer support intelligence system that processes historical customer complaints, stores and analyses them using a relational database, classifies complaint text using traditional NLP and machine learning, and exposes insights through an API and interactive dashboard.

The project aims to demonstrate practical skills in:

- Data processing and exploratory data analysis.
- SQL and relational database design.
- Natural Language Processing (NLP).
- Supervised machine learning.
- Backend/API development.
- Dashboard development and data visualization.
- Software engineering and deployment.

## 2. Dataset

**Dataset:** CFPB Consumer Complaint Database  
**Selected historical snapshot:** August 11, 2026.

The dataset contains consumer complaints submitted to the Consumer Financial Protection Bureau.

### Prediction targets

- **Primary target:** `product`
- **Secondary target:** `issue`, subject to dataset audit and feasibility.

The dataset must be inspected before making decisions about available columns, missing values, class distributions, preprocessing and modelling feasibility.

### Modelling restrictions

- No supervised urgency or priority prediction.
- No artificial urgency labels.
- No unsupported claims about predicting complaint severity.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Data processing | Pandas, NumPy |
| Database | PostgreSQL |
| Database integration | SQLAlchemy |
| Machine learning | Scikit-learn |
| Text representation | TF-IDF |
| Classification models | Logistic Regression, Linear SVM |
| Backend | FastAPI |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Version control | Git, GitHub |

The technology stack is finalized. Replacements require explicit approval.

## 4. System Architecture

The application will consist of six major components.

### 4.1 Data Ingestion and Preprocessing

- Obtain the selected CFPB dataset.
- Inspect its structure and data quality.
- Perform exploratory data analysis.
- Handle missing values and relevant inconsistencies.
- Clean and prepare complaint records.
- Prepare data for database storage and machine learning.

### 4.2 Database and SQL Analytics

- Use PostgreSQL to store processed complaint records.
- Design an appropriate relational schema.
- Load the processed dataset into the database.
- Implement meaningful analytical SQL queries.
- Generate insights that can be presented through the dashboard.

### 4.3 Machine Learning

- Prepare complaint text and target labels.
- Implement TF-IDF feature extraction.
- Train Logistic Regression and Linear SVM classifiers.
- Compare model performance.
- Evaluate using appropriate classification metrics.
- Save trained vectorizers and classifiers for inference.

The modelling workflow must maintain proper train/test separation and avoid data leakage.

### 4.4 Backend API

Develop a FastAPI application exposing:

- `GET /health` — Application health check.
- `POST /predict` — Prediction for a single complaint.
- `POST /predict/batch` — Predictions for multiple complaints.

The API must:

- Load saved model artifacts.
- Validate incoming inputs.
- Return structured prediction responses.
- Handle invalid inputs and prediction errors appropriately.

### 4.5 Interactive Dashboard

Develop a Streamlit dashboard that:

- Presents complaint analytics.
- Displays relevant visualizations using Plotly.
- Provides useful filtering and exploration capabilities.
- Integrates with the prediction API.
- Allows users to submit complaint text and view classification results.

### 4.6 Deployment and Documentation

- Test the integrated application.
- Establish a practical deployment approach.
- Document installation and setup.
- Explain system architecture and data processing.
- Document modelling methodology and actual results.
- Provide application usage instructions.
- Maintain a clean and understandable GitHub repository.

## 5. Expected Deliverables

The completed project must contain:

1. Processed complaint dataset.
2. PostgreSQL database and schema.
3. Analytical SQL queries.
4. Exploratory data analysis.
5. Trained and evaluated classification models.
6. Saved model artifacts.
7. Functional FastAPI application.
8. Interactive Streamlit dashboard.
9. Integration between the relevant components.
10. Deployment instructions or a deployed application.
11. Technical documentation.
12. Clean and organized GitHub repository.

## 6. Explicitly Excluded Features

The following are outside the approved project scope:

- Chatbots.
- LLM-based features.
- Transformer-based NLP models.
- Complex agentic AI systems.
- Supervised urgency or priority prediction.
- Unnecessary infrastructure.
- Features added merely to increase apparent complexity.

**Scope changes require explicit approval from the project owner before implementation.**

Potential improvements may be proposed and evaluated, but must not be implemented without approval.

## 7. Project Timeline

The planned duration is approximately three weeks, with an estimated total effort of 60–65 hours.

### Week 1 — Data and SQL

- Dataset inspection and EDA.
- Data cleaning and preprocessing.
- PostgreSQL setup and schema design.
- Data loading.
- Analytical SQL queries.

### Week 2 — Machine Learning and API

- Text preprocessing.
- TF-IDF implementation.
- Logistic Regression and Linear SVM.
- Model evaluation and comparison.
- Model serialization.
- FastAPI implementation.

### Week 3 — Dashboard and Completion

- Streamlit dashboard.
- Database and API integration.
- Visualizations and application testing.
- Deployment.
- Documentation.
- GitHub cleanup and final review.

These are planning milestones, not evidence of completed work.

## 8. Repository and Project Management

GitHub is the authoritative source of truth for implementation and project documentation.

The repository will maintain three central documents:

- `PROJECT_SPEC.md` — Approved project definition and scope.
- `PROJECT_STATE.md` — Current verified implementation status.
- `HANDOFF.md` — Execution session handoff information.

All implementation work must be reflected in the repository.

Execution chats must inspect the actual repository before making assumptions and must follow this specification.

Execution chats cannot independently change the approved scope.

## 9. Quality and Verification Requirements

The final application should demonstrate:

- Correct data processing.
- Appropriate model evaluation and avoidance of data leakage.
- Reproducible experiments.
- Justified model selection.
- Correct database design and SQL queries.
- API validation and error handling.
- Functional integration between components.
- Clear and useful visualizations.
- Application usability.
- Clean repository organization.
- Accurate documentation.

All performance and model claims must be supported by actual measurements and reproducible evidence.

The project should prioritize reliable implementation over unnecessary production-level complexity.

## 10. Completion Criteria

The project will be considered complete when:

- The dataset has been processed and documented.
- The PostgreSQL database is functional.
- Analytical SQL queries execute correctly.
- Classification models have been trained and evaluated.
- Model artifacts can be loaded for inference.
- FastAPI prediction endpoints work correctly.
- The Streamlit dashboard works as intended.
- The components are integrated.
- The application has been tested.
- Deployment instructions or a deployed version are available.
- Documentation is complete.
- The GitHub repository is clean and presentable.

---

**Final principle:** Build a functioning, technically credible and interview-ready customer support intelligence system. Prioritize correctness, measurable results, practical value and explainability over unnecessary sophistication.