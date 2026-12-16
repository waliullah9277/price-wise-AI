import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

PREDICTION_FILE = (
    BASE_DIR / "data" / "processed"
    / "random_forest_oof_predictions.csv"
)

FEATURE_FILE = (
    BASE_DIR / "data" / "processed"
    / "bangladesh_used_laptops_features.csv"
)


def analyze_group(df, column, title):
    print(f"\n{'=' * 65}")
    print(title)
    print("=" * 65)

    summary = (
        df.groupby(column, dropna=False)
        .agg(
            listings=("actual_price_bdt", "count"),
            MAE=("absolute_error_bdt", "mean"),
            MAPE=("absolute_percentage_error", "mean"),
            average_signed_error=("error_bdt", "mean"),
        )
        .reset_index()
        .sort_values("MAE", ascending=False)
    )

    print(
        summary.to_string(
            index=False,
            formatters={
                "MAE": "{:,.2f}".format,
                "MAPE": "{:.2f}%".format,
                "average_signed_error": "{:,.2f}".format,
            }
        )
    )


def main():
    predictions = pd.read_csv(PREDICTION_FILE)
    features = pd.read_csv(FEATURE_FILE)

    if len(predictions) != len(features):
        raise ValueError(
            "Prediction and feature datasets have different row counts."
        )

    df = pd.concat(
        [
            predictions.reset_index(drop=True),
            features.reset_index(drop=True),
        ],
        axis=1
    )

    # Actual price range
    df["price_range"] = pd.cut(
        df["actual_price_bdt"],
        bins=[0, 30000, 40000, 50000, 60000, float("inf")],
        labels=[
            "Below 30K",
            "30K-40K",
            "40K-50K",
            "50K-60K",
            "60K+"
        ]
    )

    print("\nPRICEWISE AI - ERROR GROUP ANALYSIS")
    print("Total records:", len(df))

    analyze_group(df, "brand", "ERROR BY BRAND")
    analyze_group(df, "condition", "ERROR BY CONDITION")
    analyze_group(df, "price_range", "ERROR BY ACTUAL PRICE RANGE")
    analyze_group(
        df,
        "processor_manufacturer",
        "ERROR BY PROCESSOR MANUFACTURER"
    )
    analyze_group(
        df,
        "processor_generation",
        "ERROR BY PROCESSOR GENERATION"
    )

    print("\nAnalysis completed!")


if __name__ == "__main__":
    main()