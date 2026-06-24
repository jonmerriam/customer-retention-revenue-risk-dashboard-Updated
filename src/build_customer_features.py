from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "processed" / "transactions_clean.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "customer_features.csv"

print("Loading cleaned transactions...")
df = pd.read_csv(INPUT_FILE)

df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["InvoiceDateOnly"] = pd.to_datetime(df["InvoiceDateOnly"])

print("Transactions shape:", df.shape)
print("Date range:", df["InvoiceDate"].min(), "to", df["InvoiceDate"].max())

# --------------------------------------------------
# Define a realistic churn labeling window
# --------------------------------------------------
# We predict whether a customer will churn after a cutoff date.
# Features are built only from purchases BEFORE the cutoff.
# Churn label is based on whether they purchase again in the next 90 days.

max_date = df["InvoiceDate"].max()
prediction_window_days = 90
cutoff_date = max_date - pd.Timedelta(days=prediction_window_days)

print("\nMax transaction date:", max_date)
print("Cutoff date:", cutoff_date)
print("Prediction window:", cutoff_date, "to", max_date)

historical = df[df["InvoiceDate"] <= cutoff_date].copy()
future = df[df["InvoiceDate"] > cutoff_date].copy()

print("\nHistorical transactions:", historical.shape)
print("Future transactions:", future.shape)

# Customers who existed before the cutoff
historical_customers = set(historical["CustomerID"].unique())

# Customers who purchased again in the future window
future_customers = set(future["CustomerID"].unique())

# --------------------------------------------------
# Build customer-level features from historical data
# --------------------------------------------------

invoice_summary = (
    historical
    .groupby(["CustomerID", "InvoiceNo"], as_index=False)
    .agg(
        InvoiceDate=("InvoiceDate", "min"),
        OrderRevenue=("Revenue", "sum"),
        ItemsPurchased=("Quantity", "sum"),
        UniqueProducts=("StockCode", "nunique"),
        Country=("Country", "first"),
    )
)

customer_features = (
    invoice_summary
    .groupby("CustomerID", as_index=False)
    .agg(
        FirstPurchaseDate=("InvoiceDate", "min"),
        LastPurchaseDate=("InvoiceDate", "max"),
        TotalOrders=("InvoiceNo", "nunique"),
        TotalRevenue=("OrderRevenue", "sum"),
        AvgOrderValue=("OrderRevenue", "mean"),
        MaxOrderValue=("OrderRevenue", "max"),
        TotalItemsPurchased=("ItemsPurchased", "sum"),
        AvgItemsPerOrder=("ItemsPurchased", "mean"),
        AvgUniqueProductsPerOrder=("UniqueProducts", "mean"),
        Country=("Country", "first"),
    )
)

customer_features["RecencyDays"] = (
    cutoff_date - customer_features["LastPurchaseDate"]
).dt.days

customer_features["TenureDays"] = (
    cutoff_date - customer_features["FirstPurchaseDate"]
).dt.days

customer_features["CustomerAgeDays"] = (
    customer_features["LastPurchaseDate"] - customer_features["FirstPurchaseDate"]
).dt.days

# Avoid division by zero for customers with only one day of history
customer_features["PurchaseCadenceDays"] = np.where(
    customer_features["TotalOrders"] > 1,
    customer_features["CustomerAgeDays"] / (customer_features["TotalOrders"] - 1),
    customer_features["TenureDays"]
)

customer_features["OrdersPerMonth"] = (
    customer_features["TotalOrders"] / ((customer_features["TenureDays"] + 1) / 30)
)

customer_features["RevenuePerMonth"] = (
    customer_features["TotalRevenue"] / ((customer_features["TenureDays"] + 1) / 30)
)

# Estimate how much revenue is at risk over the next 90 days
customer_features["RevenueAtRisk90D"] = customer_features["RevenuePerMonth"] * 3

# Churn label:
# 1 = customer did NOT purchase again in the next 90 days
# 0 = customer did purchase again in the next 90 days
customer_features["Churned90D"] = customer_features["CustomerID"].apply(
    lambda customer_id: 0 if customer_id in future_customers else 1
)

# Add simple customer value segment
customer_features["ValueSegment"] = pd.qcut(
    customer_features["TotalRevenue"],
    q=4,
    labels=["Low Value", "Medium Value", "High Value", "Top Value"],
    duplicates="drop",
)

# Add recency segment
def recency_segment(days):
    if days <= 30:
        return "Recently Active"
    elif days <= 60:
        return "Warming Up"
    elif days <= 90:
        return "At Risk"
    else:
        return "Dormant"

customer_features["RecencySegment"] = customer_features["RecencyDays"].apply(recency_segment)

# Clean infinite values if any
customer_features = customer_features.replace([np.inf, -np.inf], np.nan)
customer_features = customer_features.dropna().copy()

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
customer_features.to_csv(OUTPUT_FILE, index=False)

print("\nCustomer features shape:", customer_features.shape)
print("\nChurn distribution:")
print(customer_features["Churned90D"].value_counts())
print("\nChurn rate:")
print(round(customer_features["Churned90D"].mean(), 4))

print("\nRevenue at risk summary:")
print(customer_features["RevenueAtRisk90D"].describe())

print("\nPreview:")
print(customer_features.head())

print(f"\nSaved customer features to: {OUTPUT_FILE}")