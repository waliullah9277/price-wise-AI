
import pandas as pd

from pathlib import Path

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold, cross_validate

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

OUTPUT_FILE = (
    REPORT_DIR
    / "model_comparison.csv"
)


# -----------------------------------------
# Evaluation configuration
# -----------------------------------------

TARGET_COLUMN = "asking_price_bdt"
GROUP_COLUMN = "model_name"

N_SPLITS = 5
RANDOM_STATE = 42


# -----------------------------------------
# Main function
# -----------------------------------------

def main():

    print("\nPRICEWISE AI - MODEL EVALUATION")
    print("=" * 60)

    # Load dataset
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    # Validate required columns
    required_columns = (
        FEATURE_COLUMNS
        + [TARGET_COLUMN, GROUP_COLUMN]
    )

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if df[required_columns].isnull().all(axis=1).any():
        raise ValueError(
            "Invalid records detected in dataset!"
        )

    X = df[FEATURE_COLUMNS].copy()
    y = pd.to_numeric(
        df[TARGET_COLUMN],
        errors="coerce"
    )

    groups = df[GROUP_COLUMN]

    if y.isnull().any() or (y <= 0).any():
        raise ValueError(
            "Target contains missing or invalid prices!"
        )

    if groups.isnull().any():
        raise ValueError(
            "Grouping column contains missing values!"
        )

    # -----------------------------------------
    # Dataset summary
    # -----------------------------------------

    print("Dataset loaded successfully!")
    print("--------------------------------")

    print("Total records:", len(df))
    print("Input features:", len(FEATURE_COLUMNS))
    print("Unique laptop models:", groups.nunique())

    if groups.nunique() < N_SPLITS:
        raise ValueError(
            "Not enough unique groups for GroupKFold!"
        )

    # -----------------------------------------
    # Define models
    # -----------------------------------------

    models = {

        "Dummy Regressor": DummyRegressor(
            strategy="mean"
        ),

        "Ridge Regression": Ridge(
            alpha=10.0
        ),

        "Decision Tree": DecisionTreeRegressor(
            max_depth=3,
            min_samples_leaf=3,
            random_state=RANDOM_STATE
        ),

        "Random Forest": RandomForestRegressor(
            n_estimators=200,
            max_depth=5,
            min_samples_leaf=2,
            max_features=0.8,
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),
    }

    # -----------------------------------------
    # Group-based cross-validation
    # -----------------------------------------

    cv = GroupKFold(
        n_splits=N_SPLITS
    )

    # Verify group separation
    for fold, (train_idx, valid_idx) in enumerate(
        cv.split(X, y, groups),
        start=1
    ):

        train_groups = set(
            groups.iloc[train_idx]
        )

        valid_groups = set(
            groups.iloc[valid_idx]
        )

        overlap = train_groups.intersection(
            valid_groups
        )

        if overlap:
            raise ValueError(
                f"Group leakage detected in fold {fold}!"
            )

    print("\nCross-validation configuration")
    print("--------------------------------")
    print("Strategy: GroupKFold")
    print("Number of folds:", N_SPLITS)
    print("Grouping column:", GROUP_COLUMN)
    print("Group overlap: 0")

    # -----------------------------------------
    # Evaluation metrics
    # -----------------------------------------

    scoring = {
        "mae": "neg_mean_absolute_error",
        "rmse": "neg_root_mean_squared_error",
        "r2": "r2",
    }

    results = []

    print("\nStarting model evaluation...")

    # -----------------------------------------
    # Evaluate models
    # -----------------------------------------

    for model_name, model in models.items():

        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("model", model),
            ]
        )

        scores = cross_validate(
            pipeline,
            X,
            y,
            cv=cv,
            groups=groups,
            scoring=scoring,
            n_jobs=1,
            error_score="raise"
        )

        mae_scores = -scores["test_mae"]
        rmse_scores = -scores["test_rmse"]
        r2_scores = scores["test_r2"]

        result = {
            "Model": model_name,
            "MAE (BDT)": mae_scores.mean(),
            "MAE Std": mae_scores.std(),
            "RMSE (BDT)": rmse_scores.mean(),
            "RMSE Std": rmse_scores.std(),
            "R2": r2_scores.mean(),
            "R2 Std": r2_scores.std(),
        }

        results.append(result)

        print(f"\n{model_name}")
        print("--------------------------------")

        print(
            f"MAE:  BDT {mae_scores.mean():,.2f}"
        )

        print(
            f"RMSE: BDT {rmse_scores.mean():,.2f}"
        )

        print(
            f"R2:   {r2_scores.mean():.4f}"
        )

    # -----------------------------------------
    # Final model comparison
    # -----------------------------------------

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="MAE (BDT)",
        ascending=True
    ).reset_index(drop=True)

    # Save evaluation results
    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results_df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n\nFINAL MODEL COMPARISON")
    print("=" * 75)

    print(
        results_df.to_string(
            index=False,
            formatters={
                "MAE (BDT)": "{:,.2f}".format,
                "MAE Std": "{:,.2f}".format,
                "RMSE (BDT)": "{:,.2f}".format,
                "RMSE Std": "{:,.2f}".format,
                "R2": "{:.4f}".format,
                "R2 Std": "{:.4f}".format,
            }
        )
    )

    # -----------------------------------------
    # Best model
    # -----------------------------------------

    best_model = results_df.iloc[0]

    print("\nBEST PERFORMING MODEL")
    print("--------------------------------")

    print("Model:", best_model["Model"])
    print(
        f"MAE: BDT {best_model['MAE (BDT)']:,.2f}"
    )
    print(
        f"RMSE: BDT {best_model['RMSE (BDT)']:,.2f}"
    )
    print(
        f"R2: {best_model['R2']:.4f}"
    )

    print("\nEvaluation completed successfully!")
    print("Results saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
