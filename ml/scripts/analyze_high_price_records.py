import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_features.csv"
)

PREDICTION_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "random_forest_oof_predictions.csv"
)


def main():
    df = pd.read_csv(DATA_FILE)
    predictions = pd.read_csv(PREDICTION_FILE)

    # Combine original features with out-of-fold predictions
    df["predicted_price_bdt"] = predictions["predicted_price_bdt"]
    df["actual_price_bdt"] = predictions["actual_price_bdt"]

    df["absolute_error_bdt"] = (
        df["predicted_price_bdt"] - df["actual_price_bdt"]
    ).abs()

    # Inspect laptops priced at 60,000 BDT or above
    high_price = df[df["actual_price_bdt"] >= 60000].copy()

    high_price = high_price.sort_values(
        by="actual_price_bdt",
        ascending=False
    )

    columns = [
        "brand",
        "model_name",
        "processor_manufacturer",
        "processor_family",
        "processor_generation",
        "ram_gb",
        "storage_gb",
        "condition",
        "display_size_inches",
        "actual_price_bdt",
        "predicted_price_bdt",
        "absolute_error_bdt",
    ]

    print("\nHIGH-PRICE LAPTOP ANALYSIS")
    print("=" * 80)

    print("Total high-price listings:", len(high_price))

    print(
        high_price[columns].to_string(
            index=False,
            formatters={
                "actual_price_bdt": "{:,.0f}".format,
                "predicted_price_bdt": "{:,.0f}".format,
                "absolute_error_bdt": "{:,.0f}".format,
            }
        )
    )

    print("\nSOURCE DISTRIBUTION")
    print(high_price["brand"].value_counts())

    print("\nPROCESSOR DISTRIBUTION")
    print(high_price["processor_family"].value_counts())

    print("\nCONDITION DISTRIBUTION")
    print(high_price["condition"].value_counts())


if __name__ == "__main__":
    main()