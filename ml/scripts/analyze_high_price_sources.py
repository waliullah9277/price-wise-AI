import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "processed"
    / "bangladesh_used_laptops_cleaned.csv"
)

PREDICTION_FILE = (
    BASE_DIR / "data" / "processed"
    / "random_forest_oof_predictions.csv"
)


def main():
    df = pd.read_csv(DATA_FILE)
    predictions = pd.read_csv(PREDICTION_FILE)

    if len(df) != len(predictions):
        raise ValueError("Dataset and prediction row counts do not match!")

    df["predicted_price_bdt"] = predictions["predicted_price_bdt"]
    df["absolute_error_bdt"] = predictions["absolute_error_bdt"]

    high_price = df[df["asking_price_bdt"] >= 60000].copy()

    print("\nHIGH-PRICE DATA SOURCE ANALYSIS")
    print("=" * 70)

    print("\nSOURCE DISTRIBUTION")
    print(
        high_price["source_name"]
        .value_counts()
        .to_string()
    )

    print("\nHIGH-PRICE LISTING DETAILS")
    columns = [
        "brand",
        "model_name",
        "processor",
        "ram_gb",
        "storage_gb",
        "asking_price_bdt",
        "predicted_price_bdt",
        "absolute_error_bdt",
        "source_name",
        "source_url",
    ]

    print(
        high_price[columns].to_string(
            index=False,
            max_colwidth=65
        )
    )

    print("\nOVERALL SOURCE DISTRIBUTION")
    print(df["source_name"].value_counts().to_string())


if __name__ == "__main__":
    main()