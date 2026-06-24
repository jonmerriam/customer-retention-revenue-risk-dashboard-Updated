from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = ROOT / "data" / "raw" / "online_retail_II.xlsx"
OUTPUT_FILE = ROOT / "data" / "processed" / "transactions_raw_combined.csv"

print("Loading Excel file...")
print(f"File path: {RAW_FILE}")

# Read all sheets from the Excel workbook
sheets = pd.read_excel(RAW_FILE, sheet_name=None)

print("\nSheets found:")
print(list(sheets.keys()))

all_frames = []

for sheet_name, sheet_df in sheets.items():
    print(f"\nSheet: {sheet_name}")
    print("Shape:", sheet_df.shape)
    print("Columns:", sheet_df.columns.tolist())

    sheet_df["SourceSheet"] = sheet_name
    all_frames.append(sheet_df)

df = pd.concat(all_frames, ignore_index=True)

print("\nCombined shape:", df.shape)

print("\nFirst 5 rows:")
print(df.head())

print("\nColumn names:")
print(df.columns.tolist())

print("\nMissing values:")
print(df.isna().sum())

print("\nData types:")
print(df.dtypes)

# Save combined raw transaction file as CSV for faster future loading
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

print(f"\nSaved combined CSV to: {OUTPUT_FILE}")