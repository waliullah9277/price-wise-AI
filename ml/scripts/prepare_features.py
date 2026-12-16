
import pandas as pd
from pathlib import Path


# -----------------------------------------
# Project paths
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_cleaned.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_features.csv"
)


# -----------------------------------------
# Feature configuration
# -----------------------------------------

FEATURE_COLUMNS = [
    "brand",
    "model_name",
    "processor_manufacturer",
    "processor_family",
    "processor_model",
    "processor_generation",
    "ram_gb",
    "storage_gb",
    "condition",
    "display_size_inches",
    "display_touchscreen",
]

TARGET_COLUMN = "asking_price_bdt"


# -----------------------------------------
# Main function
# -----------------------------------------

def main():

    print("\nPRICEWISE AI - FEATURE PREPARATION")
    print("=" * 55)

    # Load cleaned dataset
    df = pd.read_csv(INPUT_FILE)

    print("Original dataset shape:", df.shape)

    # Check duplicate columns
    if df.columns.duplicated().any():
        raise ValueError("Duplicate columns found in input dataset!")

    # Check required columns
    required_columns = FEATURE_COLUMNS + [TARGET_COLUMN]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Select features and target
    feature_df = df[required_columns].copy()

    original_records = len(feature_df)

    # Remove records without target price
    feature_df = feature_df.dropna(
        subset=[TARGET_COLUMN]
    )

    # Convert target to numeric
    feature_df[TARGET_COLUMN] = pd.to_numeric(
        feature_df[TARGET_COLUMN],
        errors="coerce"
    )

    # Remove invalid target prices
    feature_df = feature_df.dropna(
        subset=[TARGET_COLUMN]
    )

    feature_df = feature_df[
        feature_df[TARGET_COLUMN] > 0
    ].copy()

    # Standardize processor family capitalization
    feature_df["processor_family"] = (
        feature_df["processor_family"]
        .astype("string")
        .str.strip()
        .str.lower()
        .replace({
            "core i3": "Core i3",
            "core i5": "Core i5",
            "core i7": "Core i7",
            "core i9": "Core i9",
            "ryzen 3": "Ryzen 3",
            "ryzen 5": "Ryzen 5",
            "ryzen 7": "Ryzen 7",
            "ryzen 3 pro": "Ryzen 3 Pro",
            "ryzen 5 pro": "Ryzen 5 Pro",
            "ryzen 7 pro": "Ryzen 7 Pro",
        })
    )

    # Preserve missing feature values.
    # Imputation will happen inside the ML pipeline
    # to avoid data leakage.

    # Check final dataset
    if feature_df.empty:
        raise ValueError("No valid records available for training!")

    if feature_df.columns.duplicated().any():
        raise ValueError("Duplicate feature columns detected!")

    # Save feature dataset
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    feature_df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    # -----------------------------------------
    # Dataset report
    # -----------------------------------------

    print("\nFEATURE PREPARATION COMPLETED")
    print("=" * 55)

    print("Original records:", original_records)
    print("Final records:", len(feature_df))
    print("Removed records:", original_records - len(feature_df))
    print("Total input features:", len(FEATURE_COLUMNS))
    print("Target column:", TARGET_COLUMN)

    print("\nSelected features:")

    for column in FEATURE_COLUMNS:
        print("-", column)

    print("\nMissing values:")
    print(feature_df.isnull().sum())

    print("\nDuplicate rows:", feature_df.duplicated().sum())

    print("\nTarget price statistics (BDT):")
    print(feature_df[TARGET_COLUMN].describe())

    print("\nOutput saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
