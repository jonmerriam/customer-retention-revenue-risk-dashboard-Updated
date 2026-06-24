from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

DATABASE_FILE = ROOT / "data" / "processed" / "retention_risk.db"
EXPORT_DIR = ROOT / "data" / "processed" / "dashboard_exports"

EXPORT_DIR.mkdir(parents=True, exist_ok=True)

tables_to_export = {
    "kpi_summary.csv": "SELECT * FROM vw_kpi_summary;",
    "monthly_revenue.csv": "SELECT * FROM vw_monthly_revenue;",
    "churn_by_segment.csv": "SELECT * FROM vw_churn_by_segment;",
    "country_performance.csv": "SELECT * FROM vw_country_performance;",
    "high_risk_customers.csv": "SELECT * FROM vw_high_risk_customers;",
    "product_revenue.csv": "SELECT * FROM vw_product_revenue;",
    "customer_features.csv": "SELECT * FROM customer_features;",

    "customer_churn_scores.csv": "SELECT * FROM customer_churn_scores;",
    "risk_tier_summary.csv": "SELECT * FROM vw_risk_tier_summary;",
    "action_summary.csv": "SELECT * FROM vw_action_summary;",
    "priority_customers.csv": "SELECT * FROM vw_priority_customers;",
    "model_performance.csv": "SELECT * FROM vw_model_performance;",
    "top_model_drivers.csv": "SELECT * FROM vw_top_model_drivers;",
    "revenue_risk_by_country.csv": "SELECT * FROM vw_revenue_risk_by_country;",
    "revenue_risk_by_segment.csv": "SELECT * FROM vw_revenue_risk_by_segment;",
}

print("Connecting to database...")
conn = sqlite3.connect(DATABASE_FILE)

for file_name, query in tables_to_export.items():
    print(f"Exporting {file_name}...")
    df = pd.read_sql_query(query, conn)
    output_path = EXPORT_DIR / file_name
    df.to_csv(output_path, index=False)
    print(f"  Rows: {len(df)}")
    print(f"  Saved to: {output_path}")

conn.close()

print("\nDashboard exports complete.")
print(f"Files saved in: {EXPORT_DIR}")