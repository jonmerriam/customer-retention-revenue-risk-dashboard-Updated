from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

DATABASE_FILE = ROOT / "data" / "processed" / "retention_risk.db"
SCORES_FILE = ROOT / "data" / "processed" / "customer_churn_scores.csv"
METRICS_FILE = ROOT / "data" / "processed" / "model_metrics.csv"
IMPORTANCE_FILE = ROOT / "data" / "processed" / "feature_importance.csv"

print("Loading model output files...")

scores = pd.read_csv(SCORES_FILE)
metrics = pd.read_csv(METRICS_FILE)
importance = pd.read_csv(IMPORTANCE_FILE)

print("Scores shape:", scores.shape)
print("Metrics shape:", metrics.shape)
print("Feature importance shape:", importance.shape)

print("\nConnecting to SQLite database...")
conn = sqlite3.connect(DATABASE_FILE)

scores.to_sql(
    "customer_churn_scores",
    conn,
    if_exists="replace",
    index=False
)

metrics.to_sql(
    "model_metrics",
    conn,
    if_exists="replace",
    index=False
)

importance.to_sql(
    "feature_importance",
    conn,
    if_exists="replace",
    index=False
)

cursor = conn.cursor()

print("Creating model/dashboard SQL views...")

cursor.executescript("""
DROP VIEW IF EXISTS vw_risk_tier_summary;
DROP VIEW IF EXISTS vw_action_summary;
DROP VIEW IF EXISTS vw_priority_customers;
DROP VIEW IF EXISTS vw_model_performance;
DROP VIEW IF EXISTS vw_top_model_drivers;
DROP VIEW IF EXISTS vw_revenue_risk_by_country;
DROP VIEW IF EXISTS vw_revenue_risk_by_segment;

CREATE VIEW vw_risk_tier_summary AS
SELECT
    ChurnRiskTier,
    COUNT(*) AS customers,
    ROUND(AVG(ChurnProbability), 4) AS avg_churn_probability,
    ROUND(SUM(TotalRevenue), 2) AS historical_revenue,
    ROUND(SUM(RevenueAtRisk90D), 2) AS estimated_revenue_at_risk_90d,
    ROUND(SUM(ExpectedRevenueAtRisk90D), 2) AS expected_revenue_at_risk_90d
FROM customer_churn_scores
GROUP BY ChurnRiskTier
ORDER BY expected_revenue_at_risk_90d DESC;

CREATE VIEW vw_action_summary AS
SELECT
    RecommendedAction,
    COUNT(*) AS customers,
    ROUND(AVG(ChurnProbability), 4) AS avg_churn_probability,
    ROUND(SUM(TotalRevenue), 2) AS historical_revenue,
    ROUND(SUM(ExpectedRevenueAtRisk90D), 2) AS expected_revenue_at_risk_90d
FROM customer_churn_scores
GROUP BY RecommendedAction
ORDER BY expected_revenue_at_risk_90d DESC;

CREATE VIEW vw_priority_customers AS
SELECT
    CustomerID,
    Country,
    ValueSegment,
    RecencySegment,
    ChurnRiskTier,
    RevenueRiskTier,
    RecommendedAction,
    TotalOrders,
    ROUND(TotalRevenue, 2) AS total_revenue,
    ROUND(AvgOrderValue, 2) AS avg_order_value,
    RecencyDays,
    TenureDays,
    ROUND(ChurnProbability, 4) AS churn_probability,
    ROUND(RevenueAtRisk90D, 2) AS revenue_at_risk_90d,
    ROUND(ExpectedRevenueAtRisk90D, 2) AS expected_revenue_at_risk_90d
FROM customer_churn_scores
ORDER BY expected_revenue_at_risk_90d DESC;

CREATE VIEW vw_model_performance AS
SELECT
    Model,
    ROUND(Accuracy, 4) AS accuracy,
    ROUND(Precision, 4) AS precision,
    ROUND(Recall, 4) AS recall,
    ROUND(F1, 4) AS f1,
    ROUND(ROC_AUC, 4) AS roc_auc,
    ROUND(Log_Loss, 4) AS log_loss
FROM model_metrics
ORDER BY roc_auc DESC;

CREATE VIEW vw_top_model_drivers AS
SELECT
    Feature,
    ROUND(Importance, 6) AS importance,
    ImportanceType
FROM feature_importance
ORDER BY Importance DESC
LIMIT 20;

CREATE VIEW vw_revenue_risk_by_country AS
SELECT
    Country,
    COUNT(*) AS customers,
    ROUND(AVG(ChurnProbability), 4) AS avg_churn_probability,
    ROUND(SUM(TotalRevenue), 2) AS historical_revenue,
    ROUND(SUM(ExpectedRevenueAtRisk90D), 2) AS expected_revenue_at_risk_90d
FROM customer_churn_scores
GROUP BY Country
HAVING customers >= 10
ORDER BY expected_revenue_at_risk_90d DESC;

CREATE VIEW vw_revenue_risk_by_segment AS
SELECT
    ValueSegment,
    RecencySegment,
    ChurnRiskTier,
    RevenueRiskTier,
    COUNT(*) AS customers,
    ROUND(AVG(ChurnProbability), 4) AS avg_churn_probability,
    ROUND(SUM(TotalRevenue), 2) AS historical_revenue,
    ROUND(SUM(ExpectedRevenueAtRisk90D), 2) AS expected_revenue_at_risk_90d
FROM customer_churn_scores
GROUP BY ValueSegment, RecencySegment, ChurnRiskTier, RevenueRiskTier
ORDER BY expected_revenue_at_risk_90d DESC;
""")

conn.commit()

print("\nDatabase objects:")
objects = pd.read_sql_query(
    """
    SELECT name, type
    FROM sqlite_master
    WHERE type IN ('table', 'view')
    ORDER BY type, name;
    """,
    conn
)
print(objects)

print("\nModel performance:")
print(pd.read_sql_query("SELECT * FROM vw_model_performance;", conn))

print("\nAction summary:")
print(pd.read_sql_query("SELECT * FROM vw_action_summary;", conn))

print("\nTop priority customers:")
print(pd.read_sql_query("SELECT * FROM vw_priority_customers LIMIT 10;", conn))

conn.close()

print(f"\nUpdated database saved to: {DATABASE_FILE}")