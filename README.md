# Chronic Kidney Disease (CKD) Prediction System

An end-to-end, ML-based healthcare decision support web application built with **Python**, **Flask**, and **XGBoost** for early Chronic Kidney Disease (CKD) risk assessment, featuring **SHAP-based explainability** and real-time clinical reporting.

---

## Overview

Early detection of Chronic Kidney Disease enables timely clinical intervention and prevents progression to end-stage renal failure. This system takes patient clinical biomarkers and laboratory parameters, runs an automated preprocessing and XGBoost inference pipeline, and returns a risk prediction alongside patient-specific feature attributions so clinicians can understand *why* a prediction was made.

---

## Key Features

- **Automated Clinical Data Preprocessing:** Handles missing values, encodes categorical clinical indicators, and scales numerical features using leak-free Scikit-learn pipelines.
- **High-Accuracy Risk Prediction:** Powered by a tuned **XGBoost** classifier achieving **94% prediction accuracy**, validated with **ROC-AUC** and **Precision-Recall** metrics.
- **Interpretable AI (SHAP Explainability):** Integrates **SHAP (SHapley Additive exPlanations)** to break down individual patient risk scores by biomarker contribution.
- **Real-Time Web Interface & Reporting:** Lightweight **Flask** web application supporting instant patient data entry, risk scoring, and structured clinical summary reports.

---

## Tech Stack

- **Language:** Python 3.x
- **Web Framework:** Flask
- **Machine Learning & Data Processing:** XGBoost, Scikit-learn, Pandas, NumPy
- **Explainability & Visualization:** SHAP, Matplotlib / Seaborn
- **Frontend:** HTML5, CSS3, Bootstrap / Jinja2 Templates

---

## Model Performance

| Metric | Score / Validation |
| :--- | :--- |
| **Accuracy** | **94%** |
| **Evaluation Suite** | ROC-AUC Curve, Precision-Recall Curve, Confusion Matrix |
| **Explainability** | Local & Global SHAP Feature Importance |

---

## Project Structure

```text
ckd/
├── app.py                  # Flask application & inference routes
├── model/                  # Serialized XGBoost model & preprocessing pipeline
├── notebooks/              # EDA, feature selection, training & SHAP evaluation
├── templates/              # HTML templates for input form & prediction report
├── static/                 # CSS stylesheets and generated SHAP plots
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
