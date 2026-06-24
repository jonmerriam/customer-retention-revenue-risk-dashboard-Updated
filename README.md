# Customer Retention & Revenue Risk Dashboard

## Project Overview

This project analyzes customer retention and revenue risk for an online retail business using transaction-level purchase history. The goal is to identify customers most likely to churn within a 90-day window, estimate expected revenue exposure, and recommend targeted retention actions.

Unlike generic churn datasets with a pre-built churn label, this project defines churn from customer transaction behavior. Customers were labeled as churned if they purchased before a cutoff date but did not purchase again during the following 90-day period.

The final deliverable includes a Python data pipeline, SQLite analytics layer, churn prediction model, Power BI dashboard, SQL queries, and business insights report.

---

## Dashboard Preview

### Executive Summary

![Executive Summary](assets/executive_summary.png)

### Customer Risk & Retention Actions

![Customer Risk](assets/customer_risk.png)

### Model Performance & Churn Drivers

![Model Performance](assets/model_performance.png)

---

## Tools & Technologies

* Python
* pandas
* NumPy
* scikit-learn
* SQLite
* Power BI
* SQL
* Excel / CSV data processing
* Git & GitHub

---

## Dataset

This project uses the UCI Online Retail II dataset, which contains historical online retail transactions from a UK-based retailer between December 2009 and December 2011.

Raw data is not included in this repository. The dataset can be downloaded from the UCI Machine Learning Repository.

---

## Project Workflow

1. Load and inspect raw transaction data
2. Clean invalid transactions, cancellations, missing customers, and unusable records
3. Engineer customer-level features from transaction history
4. Define 90-day churn from purchase behavior
5. Build a SQLite database and SQL analytics views
6. Train and evaluate churn prediction models
7. Score customers by churn probability and expected revenue risk
8. Export dashboard-ready tables
9. Build a Power BI dashboard
10. Summarize key business findings and recommendations

---

## Key Metrics

After cleaning and feature engineering:

* 805,549 valid purchase transactions
* 5,281 modeled customers
* 36,969 unique invoices
* Approximately $17.74M in cleaned transaction revenue
* 56.6% engineered 90-day churn rate

---

## Churn Definition

A customer was labeled as churned if:

> The customer made at least one purchase before the cutoff date but did not make another purchase in the following 90 days.

This approach simulates a realistic business retention problem where churn must be inferred from purchase inactivity rather than supplied as a labeled field.

---

## Model Performance

Two models were evaluated: Logistic Regression and Random Forest.

The Random Forest model performed best:

| Model               | Accuracy | Precision | Recall |    F1 | ROC-AUC | Log Loss |
| ------------------- | -------: | --------: | -----: | ----: | ------: | -------: |
| Random Forest       |    0.756 |     0.780 |  0.793 | 0.787 |   0.817 |    0.521 |
| Logistic Regression |    0.737 |     0.789 |  0.731 | 0.759 |   0.807 |    0.532 |

Recall was important because the business goal is to identify customers likely to churn before revenue is lost.

---

## Key Churn Drivers

The strongest churn prediction drivers included:

* Orders per month
* Recency days
* Revenue per month
* Purchase cadence days
* Total items purchased
* Total revenue
* Total orders

These drivers make business sense because customers with declining frequency, longer gaps between purchases, and lower engagement are more likely to become inactive.

---

## Business Recommendations

The dashboard groups customers into recommended retention actions:

* **Monitor high-value account**: High-value customers with meaningful revenue exposure
* **Priority retention outreach**: Customers with high churn risk and high expected revenue at risk
* **Reactivation campaign**: Customers with high churn probability but lower revenue exposure
* **Standard lifecycle marketing**: Lower-risk customers who should continue receiving regular engagement

A key finding is that retention prioritization should consider both churn probability and revenue impact. The highest churn-risk customers are not always the customers with the greatest expected revenue exposure.

---

## Repository Structure

```text
Customer Retention Revenue Risk/
│
├── assets/
│   ├── executive_summary.png
│   ├── customer_risk.png
│   └── model_performance.png
│
├── dashboards/
│   └── customer_retention_revenue_risk.pbix
│
├── reports/
│   └── business_insights.md
│
├── sql/
│   └── analysis_queries.sql
│
├── src/
│   ├── load_and_inspect.py
│   ├── clean_transactions.py
│   ├── build_customer_features.py
│   ├── build_database.py
│   ├── train_churn_model.py
│   ├── update_database_with_scores.py
│   └── export_dashboard_tables.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## How to Run the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline scripts in order:

```bash
python src/load_and_inspect.py
python src/clean_transactions.py
python src/build_customer_features.py
python src/build_database.py
python src/train_churn_model.py
python src/update_database_with_scores.py
python src/export_dashboard_tables.py
```

Open the Power BI dashboard:

```text
dashboards/customer_retention_revenue_risk.pbix
```

---

## Data & Model Notice

The raw dataset, processed data files, SQLite database, and trained model files are not included in this repository to keep the project lightweight.

Excluded files include:

* `data/raw/`
* `data/processed/`
* `models/`
* `.db` / `.sqlite` files

---

## Project Outcome

This project demonstrates an end-to-end business analytics workflow: transforming raw retail transactions into customer-level churn features, training a predictive model, estimating revenue at risk, creating SQL analytics views, and building an executive Power BI dashboard with actionable retention recommendations.
