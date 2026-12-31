# Customer Support Intelligence System

**Ticket Classification and Analytics using NLP, Machine Learning and SQL**

An end-to-end customer complaint intelligence system built using Python, PostgreSQL, Scikit-learn, FastAPI and Streamlit.

The project aims to transform historical customer complaints into structured, searchable and actionable insights through data analytics and automated text classification.

> **Development Status:** Initial setup and project documentation.

---

## Project Overview

Customer support teams receive large volumes of complaints containing information about different products, services and customer issues.

Manually organizing and analysing these complaints can be time-consuming.

This project aims to build a system that:

- Processes historical customer complaint data.
- Stores complaint records in a PostgreSQL database.
- Performs analytical queries to identify complaint patterns and trends.
- Uses NLP and machine learning to classify complaints based on their textual descriptions.
- Exposes predictions through a REST API.
- Presents analytical insights through an interactive dashboard.

## Dataset

**Source:** Consumer Financial Protection Bureau (CFPB)

**Dataset:** CFPB Consumer Complaint Database

**Selected historical snapshot:** August 11, 2026.

The primary machine learning objective is to predict the complaint `product` category from complaint text.

The `issue` category may be explored as a secondary prediction target, subject to dataset quality and feasibility.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data processing | Pandas, NumPy |
| Database | PostgreSQL |
| Database integration | SQLAlchemy |
| NLP and ML | Scikit-learn |
| Text representation | TF-IDF |
| Classification | Logistic Regression, Linear SVM |
| Backend | FastAPI |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Version control | Git, GitHub |

## Planned System Architecture

```text
            CFPB Complaint Dataset
                      |
                      v
            Data Processing / EDA
                      |
             +--------+--------+
             |                 |
             v                 v
       PostgreSQL          ML Pipeline
             |             TF-IDF + Models
             |                 |
             v                 v
       SQL Analytics       Model Artifacts
             |                 |
             v                 v
             |              FastAPI
             |                 |
             +--------+--------+
                      |
                      v
              Streamlit Dashboard
                      |
                      v
             Analytics and Predictions
```

## Planned Features

### 1. Data Processing and Analysis
- Dataset inspection and exploratory data analysis.
- Data cleaning and preprocessing.
- Complaint distribution and trend analysis.

### 2. Database and SQL Analytics
- PostgreSQL database.
- Structured complaint storage.
- Analytical SQL queries.

### 3. Machine Learning
- TF-IDF text representation.
- Logistic Regression classifier.
- Linear SVM classifier.
- Model evaluation and comparison.
- Saved model artifacts for inference.

### 4. REST API
- Health-check endpoint.
- Single complaint prediction.
- Batch complaint prediction.
- Input validation and structured responses.

### 5. Interactive Dashboard
- Complaint analytics and visualizations.
- Interactive filtering.
- Complaint classification through the prediction API.

## Repository Structure

```text
customer-support-intelligence-system/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│
├── src/
│   ├── data/
│   ├── database/
│   ├── models/
│   ├── api/
│   └── dashboard/
│
├── sql/
├── artifacts/
│   └── models/
│
├── reports/
│   └── figures/
│
├── tests/
│
├── PROJECT_SPEC.md
├── PROJECT_STATE.md
├── HANDOFF.md
├── README.md
├── requirements.txt
└── .gitignore
```

## Project Documentation

| Document | Description |
|---|---|
| [PROJECT_SPEC.md](PROJECT_SPEC.md) | Project objectives, architecture and approved scope |
| [PROJECT_STATE.md](PROJECT_STATE.md) | Current implementation progress |
| [HANDOFF.md](HANDOFF.md) | Execution session handoffs |

## Development Roadmap

- [ ] Dataset acquisition and exploratory data analysis.
- [ ] Data cleaning and preprocessing.
- [ ] PostgreSQL setup and database design.
- [ ] Analytical SQL queries.
- [ ] TF-IDF and classification models.
- [ ] Model evaluation and serialization.
- [ ] FastAPI prediction service.
- [ ] Streamlit dashboard.
- [ ] System integration and testing.
- [ ] Deployment and documentation.

## Project Scope

This project focuses on traditional NLP, supervised machine learning, relational database analytics and practical application development.

It does not include chatbot functionality, LLM-based features, transformer-based NLP models or unsupported urgency prediction.

## Development Status

This repository currently contains the initial project structure and documentation. Application implementation and experimental results will be added as development progresses.

---

**Author:** Tarun Teja K V  
**Institution:** National Institute of Technology Karnataka (NITK)