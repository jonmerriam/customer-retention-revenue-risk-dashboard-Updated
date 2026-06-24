from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

TRANSACTIONS_FILE = ROOT / "data" / "processed" / "transactions_clean.csv"
CUSTOMERS_FILE = ROOT / "data" / "processed" / "customer_features.csv"
DATABASE_FILE = ROOT / "data" / "processed" / "retention_risk.db"

print("Loading processed CSV files...")

transactions = pd.read_csv(TRANSACTIONS_FILE)
customers = pd.read_csv(CUSTOMERS_FILE)

print("Transactions shape:", transactions.shape)
print("Customer features shape:", customers.shape)

print("\nCreating SQLite database...")
conn = sqlite3.connect(DATABASE_FILE)

transactions.to_sql(
    "transactions",
    conn,
    if_exists="replace",
    index=False
)

customers.to_sql(
    "customer_features",
    conn,
    if_exists="replace",
    index=False
)

cursor = conn.cursor()

print("Creating SQL views...")

cursor.executescript("""
DROP VIEW IF EXISTS vw_kpi_summary;
DROP VIEW IF EXISTS vw_monthly_revenue;
DROP VIEW IF EXISTS vw_churn_by_segment;
DROP VIEW IF EXISTS vw_country_performance;
DROP VIEW IF EXISTS vw_high_risk_customers;
DROP VIEW IF EXISTS vw_product_revenue;

CREATE VIEW vw_kpi_summary AS
SELECT
    COUNT(*) AS total_customers,
    SUM(Churned90D) AS churned_customers,
    ROUND(AVG(Churned90D), 4) AS churn_rate,
    ROUND(SUM(TotalRevenue), 2) AS historical_revenue,
    ROUND(SUM(RevenueAtRisk90D), 2) AS estimated_revenue_at_risk_90d,
    ROUND(AVG(TotalOrders), 2) AS avg_orders_per_customer,
    ROUND(AVG(TotalRevenue), 2) AS avg_customer_revenue
FROM customer_features;

CREATE VIEW vw_monthly_revenue AS
SELECT
    InvoiceMonth,
    COUNT(DISTINCT InvoiceNo) AS total_orders,
    COUNT(DISTINCT CustomerID) AS active_customers,
    ROUND(SUM(Revenue), 2) AS total_revenue,
    ROUND(SUM(Revenue) / COUNT(DISTINCT InvoiceNo), 2) AS avg_order_value
FROM transactions
GROUP BY InvoiceMonth
ORDER BY InvoiceMonth;

CREATE VIEW vw_churn_by_segment AS
SELECT
    ValueSegment,
    RecencySegment,
    COUNT(*) AS customers,
    SUM(Churned90D) AS churned_customers,
    ROUND(AVG(Churned90D), 4) AS churn_rate,
    ROUND(SUM(TotalRevenue), 2) AS historical_revenue,
    ROUND(SUM(RevenueAtRisk90D), 2) AS revenue_at_risk_90d
FROM customer_features
GROUP BY ValueSegment, RecencySegment
ORDER BY revenue_at_risk_90d DESC;

CREATE VIEW vw_country_performance AS
SELECT
    Country,
    COUNT(*) AS customers,
    SUM(Churned90D) AS churned_customers,
    ROUND(AVG(Churned90D), 4) AS churn_rate,
    ROUND(SUM(TotalRevenue), 2) AS historical_revenue,
    ROUND(SUM(RevenueAtRisk90D), 2) AS revenue_at_risk_90d,
    ROUND(AVG(AvgOrderValue), 2) AS avg_order_value
FROM customer_features
GROUP BY Country
HAVING customers >= 10
ORDER BY revenue_at_risk_90d DESC;

CREATE VIEW vw_high_risk_customers AS
SELECT
    CustomerID,
    Country,
    ValueSegment,
    RecencySegment,
    TotalOrders,
    ROUND(TotalRevenue, 2) AS total_revenue,
    ROUND(AvgOrderValue, 2) AS avg_order_value,
    RecencyDays,
    TenureDays,
    ROUND(RevenueAtRisk90D, 2) AS revenue_at_risk_90d,
    Churned90D
FROM customer_features
WHERE ValueSegment IN ('High Value', 'Top Value')
ORDER BY revenue_at_risk_90d DESC;

CREATE VIEW vw_product_revenue AS
SELECT
    StockCode,
    Description,
    COUNT(DISTINCT InvoiceNo) AS orders,
    COUNT(DISTINCT CustomerID) AS customers,
    SUM(Quantity) AS units_sold,
    ROUND(SUM(Revenue), 2) AS total_revenue
FROM transactions
GROUP BY StockCode, Description
HAVING total_revenue > 0
ORDER BY total_revenue DESC;
""")

conn.commit()

print("\nChecking database tables/views...")

tables = pd.read_sql_query(
    """
    SELECT name, type
    FROM sqlite_master
    WHERE type IN ('table', 'view')
    ORDER BY type, name;
    """,
    conn
)

print(tables)

print("\nKPI summary:")
print(pd.read_sql_query("SELECT * FROM vw_kpi_summary;", conn))

conn.close()

print(f"\nSaved SQLite database to: {DATABASE_FILE}")