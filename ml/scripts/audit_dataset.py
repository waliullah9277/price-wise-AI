
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_combined.csv"
)

def main():
    df = pd.read_csv(FILE)

    print("\n========== DATASET OVERVIEW ==========")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\n========== DATA TYPES ==========")
    print(df.dtypes)

    print("\n========== MISSING VALUES ==========")
    missing = df.isnull().sum()
    missing_percent = (missing / len(df) * 100).round(2)

    missing_report = pd.DataFrame({
        "missing_count": missing,
        "missing_percent": missing_percent
    })

    print(missing_report.to_string())

    print("\n========== BRAND DISTRIBUTION ==========")
    print(df["brand"].value_counts(dropna=False))

    print("\n========== CONDITION DISTRIBUTION ==========")
    print(df["condition"].value_counts(dropna=False))

    print("\n========== SOURCE DISTRIBUTION ==========")
    print(df["source_name"].value_counts(dropna=False))

    print("\n========== PRICE ANALYSIS ==========")
    print(df["asking_price_bdt"].describe())

    print("\n========== INVALID PRICE CHECK ==========")
    prices = pd.to_numeric(
        df["asking_price_bdt"],
        errors="coerce"
    )

    print("Missing/non-numeric prices:", prices.isna().sum())
    print("Zero or negative prices:", (prices <= 0).sum())

    print("\n========== INVALID SPECIFICATIONS ==========")
    for col in ["ram_gb", "storage_gb"]:
        values = pd.to_numeric(df[col], errors="coerce")
        print(f"{col}: missing/non-numeric =", values.isna().sum())
        print(f"{col}: zero/negative =", (values <= 0).sum())

    print("\n========== PROCESSOR VALUES ==========")
    print(df["processor"].value_counts(dropna=False).head(20))

    print("\n========== SAMPLE RECORDS ==========")
    print(df.head(5).to_string(index=False))

    print("\n========== AUDIT COMPLETED ==========")


if __name__ == "__main__":
    main()
