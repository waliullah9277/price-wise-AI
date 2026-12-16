
import pandas as pd

from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from preprocessing import preprocessor, FEATURE_COLUMNS


# -----------------------------------------
# Project paths
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_features.csv"
)

REPORT_DIR = BASE_DIR / "reports"


# -----------------------------------------
# Model configuration
# -----------------------------------------

MODELS = {
    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=5,
        min_samples_leaf=2,
        max_features=0.8,
        random_state=42,
        n_jobs=-1
    ),

    "Ridge Regression": Ridge(
        alpha=10.0
    ),
}


# -----------------------------------------
# Analysis configuration
# -----------------------------------------

PRICE_BINS = [
    0,
    30000,
    45000,
    float("inf")
]

PRICE_LABELS = [
    "Low (<= 30,000)",
    "Medium (30,001 - 45,000)",
    "High (> 45,000)"
]


# -----------------------------------------
# Helper functions
# -----------------------------------------

def calculate_metrics(actual, predicted):

    return {
        "MAE (BDT)": mean_absolute_error(
            actual,
            predicted
        ),

        "RMSE (BDT)": mean_squared_error(
            actual,
            predicted
        ) ** 0.5,

        "R2": r2_score(
            actual,
            predicted
        ),

        "MAPE (%)": (
            (
                (actual - predicted).abs()
                / actual
            ).mean() * 100
        )
    }


def analyze_group(results, group_column):

    report = (
        results.groupby(
            group_column,
            observed=True
        )
        .agg(
            Records=("actual_price_bdt", "size"),
            MAE_BDT=("absolute_error_bdt", "mean"),
            Mean_Error_BDT=("error_bdt", "mean"),
            MAPE_Percent=(
                "absolute_percentage_error",
                "mean"
            )
        )
        .reset_index()
        .sort_values(
            by="MAE_BDT",
            ascending=False
        )
    )

    return report


# -----------------------------------------
# Main function
# -----------------------------------------

def main():

    print("\nPRICEWISE AI - PREDICTION ERROR ANALYSIS")
    print("=" * 60)

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df = pd.read_csv(DATA_FILE)

    X = df[FEATURE_COLUMNS].copy()

    y = df["asking_price_bdt"].copy()

    groups = df["model_name"]

    if groups.nunique() < 5:
        raise ValueError(
            "At least 5 unique laptop models are required."
        )

    # -----------------------------------------
    # Cross-validation
    # -----------------------------------------

    cv = GroupKFold(n_splits=5)

    print("Total records:", len(df))
    print("Unique models:", groups.nunique())
    print("Cross-validation: 5-fold GroupKFold")
    print("Grouping: model_name")

    # -----------------------------------------
    # Price segments
    # -----------------------------------------

    price_segments = pd.cut(
        y,
        bins=PRICE_BINS,
        labels=PRICE_LABELS,
        include_lowest=True
    )

    all_predictions = []
    comparison_results = []

    # -----------------------------------------
    # Evaluate each candidate model
    # -----------------------------------------

    for model_name, model in MODELS.items():

        print(f"\n{'=' * 60}")
        print(model_name)
        print("=" * 60)

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", model)
            ]
        )

        # Generate out-of-fold predictions
        predictions = cross_val_predict(
            pipeline,
            X,
            y,
            cv=cv,
            groups=groups,
            n_jobs=-1
        )

        results = pd.DataFrame({
            "model_name": df["model_name"],
            "brand": df["brand"],
            "processor_family": df["processor_family"],
            "actual_price_bdt": y,
            "predicted_price_bdt": predictions,
            "price_segment": price_segments.astype("string")
        })

        # Positive error = overprediction
        # Negative error = underprediction

        results["error_bdt"] = (
            results["predicted_price_bdt"]
            - results["actual_price_bdt"]
        )

        results["absolute_error_bdt"] = (
            results["error_bdt"].abs()
        )

        results["absolute_percentage_error"] = (
            results["absolute_error_bdt"]
            / results["actual_price_bdt"]
        ) * 100

        results["model_type"] = model_name

        # -----------------------------------------
        # Overall metrics
        # -----------------------------------------

        metrics = calculate_metrics(
            y,
            pd.Series(predictions, index=y.index)
        )

        comparison_results.append({
            "Model": model_name,
            **metrics
        })

        print("\nOverall performance:")

        for metric, value in metrics.items():

            if "BDT" in metric:
                print(f"{metric}: BDT {value:,.2f}")
            else:
                print(f"{metric}: {value:.4f}")

        print(
            "\nOverpredictions:",
            (results["error_bdt"] > 0).sum()
        )

        print(
            "Underpredictions:",
            (results["error_bdt"] < 0).sum()
        )

        # -----------------------------------------
        # Save detailed predictions
        # -----------------------------------------

        filename = (
            model_name.lower()
            .replace(" ", "_")
        )

        prediction_file = (
            REPORT_DIR
            / f"{filename}_oof_predictions.csv"
        )

        results.to_csv(
            prediction_file,
            index=False,
            encoding="utf-8-sig"
        )

        # -----------------------------------------
        # Brand-wise analysis
        # -----------------------------------------

        brand_report = analyze_group(
            results,
            "brand"
        )

        brand_file = (
            REPORT_DIR
            / f"{filename}_brand_error_analysis.csv"
        )

        brand_report.to_csv(
            brand_file,
            index=False,
            encoding="utf-8-sig"
        )

        print("\nBrand-wise MAE:")
        print(
            brand_report.to_string(
                index=False,
                formatters={
                    "MAE_BDT": "{:,.2f}".format,
                    "Mean_Error_BDT": "{:,.2f}".format,
                    "MAPE_Percent": "{:.2f}%".format
                }
            )
        )

        # -----------------------------------------
        # Price segment analysis
        # -----------------------------------------

        segment_report = analyze_group(
            results,
            "price_segment"
        )

        segment_file = (
            REPORT_DIR
            / f"{filename}_price_segment_analysis.csv"
        )

        segment_report.to_csv(
            segment_file,
            index=False,
            encoding="utf-8-sig"
        )

        print("\nPrice segment analysis:")
        print(
            segment_report.to_string(
                index=False,
                formatters={
                    "MAE_BDT": "{:,.2f}".format,
                    "Mean_Error_BDT": "{:,.2f}".format,
                    "MAPE_Percent": "{:.2f}%".format
                }
            )
        )

        # -----------------------------------------
        # Largest prediction errors
        # -----------------------------------------

        worst_predictions = results.nlargest(
            10,
            "absolute_error_bdt"
        )

        print("\n10 largest prediction errors:")

        print(
            worst_predictions[
                [
                    "model_name",
                    "brand",
                    "actual_price_bdt",
                    "predicted_price_bdt",
                    "error_bdt",
                    "absolute_error_bdt",
                    "absolute_percentage_error"
                ]
            ].to_string(
                index=False,
                formatters={
                    "actual_price_bdt": "{:,.0f}".format,
                    "predicted_price_bdt": "{:,.0f}".format,
                    "error_bdt": "{:,.0f}".format,
                    "absolute_error_bdt": "{:,.0f}".format,
                    "absolute_percentage_error": "{:.2f}%".format
                }
            )
        )

        all_predictions.append(results)

        print("\nSaved prediction file:")
        print(prediction_file)

    # -----------------------------------------
    # Final model comparison
    # -----------------------------------------

    comparison_df = pd.DataFrame(
        comparison_results
    )

    comparison_df = comparison_df.sort_values(
        by="MAE (BDT)"
    )

    comparison_file = (
        REPORT_DIR
        / "oof_model_comparison.csv"
    )

    comparison_df.to_csv(
        comparison_file,
        index=False,
        encoding="utf-8-sig"
    )

    # Combined prediction dataset
    combined_predictions = pd.concat(
        all_predictions,
        ignore_index=True
    )

    combined_file = (
        REPORT_DIR
        / "all_models_oof_predictions.csv"
    )

    combined_predictions.to_csv(
        combined_file,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n\nFINAL OOF MODEL COMPARISON")
    print("=" * 70)

    print(
        comparison_df.to_string(
            index=False,
            formatters={
                "MAE (BDT)": "{:,.2f}".format,
                "RMSE (BDT)": "{:,.2f}".format,
                "R2": "{:.4f}".format,
                "MAPE (%)": "{:.2f}%".format
            }
        )
    )

    print("\nAnalysis completed successfully!")

    print("\nReports saved in:")
    print(REPORT_DIR)


if __name__ == "__main__":
    main()
