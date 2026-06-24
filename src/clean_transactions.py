from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "processed" / "transactions_raw_combined.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "transactions_clean.csv"

print("Loading combined transactions...")
df = pd.read_csv(INPUT_FILE)

print("Original shape:", df.shape)
print("Original columns:", df.columns.tolist())

# Standardize column names
df.columns = (
    df.columns
    .str.strip()
    .str.replace(" ", "_")
    .str.replace("-", "_")
)

# Rename common columns to cleaner names
df = df.rename(columns={
    "Invoice": "InvoiceNo",
    "StockCode": "StockCode",
    "Description": "Description",
    "Quantity": "Quantity",
    "InvoiceDate": "InvoiceDate",
    "Price": "UnitPrice",
    "Customer_ID": "CustomerID",
    "Country": "Country",
})

# Convert data types
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
df["CustomerID"] = pd.to_numeric(df["CustomerID"], errors="coerce")

# Flag cancellations/returns
df["InvoiceNo"] = df["InvoiceNo"].astype(str)
df["IsCancellation"] = df["InvoiceNo"].str.startswith("C")
df["IsReturn"] = df["Quantity"] < 0

# Revenue calculation
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

# Remove rows that are not usable for customer-level retention analysis
df_clean = df.copy()

df_clean = df_clean.dropna(subset=[
    "InvoiceNo",
    "StockCode",
    "InvoiceDate",
    "Quantity",
    "UnitPrice",
    "CustomerID",
    "Country",
])

# Keep only normal purchases for the main cleaned transaction table
# We are not deleting returns forever; we already flagged them above.
df_clean = df_clean[
    (df_clean["Quantity"] > 0) &
    (df_clean["UnitPrice"] > 0) &
    (df_clean["IsCancellation"] == False)
].copy()

# Clean CustomerID format
df_clean["CustomerID"] = df_clean["CustomerID"].astype(int).astype(str)

# Add date features
df_clean["InvoiceDateOnly"] = df_clean["InvoiceDate"].dt.date
df_clean["InvoiceMonth"] = df_clean["InvoiceDate"].dt.to_period("M").astype(str)
df_clean["InvoiceYear"] = df_clean["InvoiceDate"].dt.year
df_clean["InvoiceQuarter"] = df_clean["InvoiceDate"].dt.to_period("Q").astype(str)

# Save cleaned transactions
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df_clean.to_csv(OUTPUT_FILE, index=False)

print("\nCleaned shape:", df_clean.shape)
print("\nDate range:")
print(df_clean["InvoiceDate"].min(), "to", df_clean["InvoiceDate"].max())

print("\nUnique customers:", df_clean["CustomerID"].nunique())
print("Unique invoices:", df_clean["InvoiceNo"].nunique())
print("Total revenue:", round(df_clean["Revenue"].sum(), 2))

print("\nMissing values after cleaning:")
print(df_clean.isna().sum())

print(f"\nSaved cleaned transactions to: {OUTPUT_FILE}")