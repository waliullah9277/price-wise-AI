
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold, cross_validate


from preprocessing import preprocessor, FEATURE_COLUMNS


# =================================================
# PROJECT PATHS
# =================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_features.csv"
)

REPORT_DIR = BASE_DIR / "reports"

OUTPUT_FILE = REPORT_DIR / "model_comparison.csv"

FOLD_OUTPUT_FILE = REPORT_DIR / "model_fold_results.csv"


# =================================================
# EVALUATION CONFIGURATION
# =================================================

TARGET_COLUMN = "asking_price_bdt"
GROUP_COLUMN = "model_name"

N_SPLITS = 5
RANDOM_STATE = 42


# =================================================
# MAIN FUNCTION
# =================================================

def main():

    print("\n" + "=" * 70)
    print("PRICEWISE AI - MACHINE LEARNING MODEL EVALUATION")
    print("=" * 70)

    # ---------------------------------------------
    # 1. LOAD DATASET
    # ---------------------------------------------

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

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
            f"Missing required columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("Dataset is empty!")

    if df[required_columns].isnull().all(axis=1).any():
        raise ValueError(
            "Completely empty records detected!"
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

    # ---------------------------------------------
    # 2. DATASET SUMMARY
    # ---------------------------------------------

    print("\nDATASET SUMMARY")
    print("-" * 70)

    print(f"Total records       : {len(df)}")
    print(f"Input features      : {len(FEATURE_COLUMNS)}")
    print(f"Unique laptop models: {groups.nunique()}")
    print(f"Target variable     : {TARGET_COLUMN}")
    print(f"Grouping variable   : {GROUP_COLUMN}")

    if groups.nunique() < N_SPLITS:
        raise ValueError(
            "Not enough unique groups for GroupKFold!"
        )

    # ---------------------------------------------
    # 3. DEFINE MODELS
    # ---------------------------------------------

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

    # ---------------------------------------------
    # 4. GROUP-BASED CROSS VALIDATION
    # ---------------------------------------------

    cv = GroupKFold(
        n_splits=N_SPLITS
    )

    # Verify that groups do not overlap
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

    print("\nCROSS-VALIDATION CONFIGURATION")
    print("-" * 70)

    print("Strategy          : GroupKFold")
    print(f"Number of folds   : {N_SPLITS}")
    print(f"Grouping column   : {GROUP_COLUMN}")
    print("Group overlap     : 0")

    # ---------------------------------------------
    # 5. EVALUATION METRICS
    # ---------------------------------------------

    scoring = {

        "mae": "neg_mean_absolute_error",

        "mse": "neg_mean_squared_error",

        "rmse": "neg_root_mean_squared_error",

        "r2": "r2",

    }

    results = []
    fold_results = []

    # ---------------------------------------------
    # 6. EVALUATE MODELS
    # ---------------------------------------------

    print("\nSTARTING MODEL EVALUATION")
    print("=" * 70)

    for model_name, model in models.items():

        print(f"\nEvaluating: {model_name}")
        print("-" * 70)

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
            error_score="raise",
            return_train_score=False
        )

        # Convert negative sklearn scores to positive errors
        mae_scores = -scores["test_mae"]

        mse_scores = -scores["test_mse"]

        rmse_scores = -scores["test_rmse"]

        r2_scores = scores["test_r2"]

        # -----------------------------------------
        # MODEL SUMMARY
        # -----------------------------------------

        result = {

            "Model": model_name,

            "MAE (BDT)": mae_scores.mean(),

            "MAE Std": mae_scores.std(),

            "MSE (BDT^2)": mse_scores.mean(),

            "MSE Std": mse_scores.std(),

            "RMSE (BDT)": rmse_scores.mean(),

            "RMSE Std": rmse_scores.std(),

            "R2": r2_scores.mean(),

            "R2 Std": r2_scores.std(),

        }

        results.append(result)

        # -----------------------------------------
        # INDIVIDUAL FOLD RESULTS
        # -----------------------------------------

        for fold_number in range(N_SPLITS):

            fold_results.append({

                "Model": model_name,

                "Fold": fold_number + 1,

                "MAE (BDT)": mae_scores[fold_number],

                "MSE (BDT^2)": mse_scores[fold_number],

                "RMSE (BDT)": rmse_scores[fold_number],

                "R2": r2_scores[fold_number],

            })

        # -----------------------------------------
        # PRINT MODEL RESULTS
        # -----------------------------------------

        print(
            f"MAE  : BDT {mae_scores.mean():,.2f}"
        )

        print(
            f"MSE  : {mse_scores.mean():,.2f}"
        )

        print(
            f"RMSE : BDT {rmse_scores.mean():,.2f}"
        )

        print(
            f"R2   : {r2_scores.mean():.4f}"
        )

    # ---------------------------------------------
    # 7. FINAL MODEL COMPARISON
    # ---------------------------------------------

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="MAE (BDT)",
        ascending=True
    ).reset_index(drop=True)

    fold_results_df = pd.DataFrame(fold_results)

    # ---------------------------------------------
    # 8. SAVE REPORTS
    # ---------------------------------------------

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results_df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    fold_results_df.to_csv(
        FOLD_OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    # ---------------------------------------------
    # 9. PRINT FINAL COMPARISON
    # ---------------------------------------------

    print("\n\nFINAL MODEL COMPARISON")
    print("=" * 110)

    print(
        results_df.to_string(
            index=False,
            formatters={

                "MAE (BDT)": "{:,.2f}".format,

                "MAE Std": "{:,.2f}".format,

                "MSE (BDT^2)": "{:,.2f}".format,

                "MSE Std": "{:,.2f}".format,

                "RMSE (BDT)": "{:,.2f}".format,

                "RMSE Std": "{:,.2f}".format,

                "R2": "{:.4f}".format,

                "R2 Std": "{:.4f}".format,

            }
        )
    )

    # ---------------------------------------------
    # 10. BEST PERFORMING MODEL
    # ---------------------------------------------

    best_model = results_df.iloc[0]

    print("\nBEST PERFORMING MODEL")
    print("=" * 70)

    print(f"Model: {best_model['Model']}")

    print(
        f"MAE : BDT {best_model['MAE (BDT)']:,.2f}"
    )

    print(
        f"MSE : {best_model['MSE (BDT^2)']:,.2f}"
    )

    print(
        f"RMSE: BDT {best_model['RMSE (BDT)']:,.2f}"
    )

    print(
        f"R2  : {best_model['R2']:.4f}"
    )

    # ---------------------------------------------
    # 11. REPORT LOCATIONS
    # ---------------------------------------------

    print("\nEVALUATION COMPLETED SUCCESSFULLY!")
    print("=" * 70)

    print("\nGenerated reports:")

    print(f"1. Model comparison: {OUTPUT_FILE}")

    print(f"2. Fold results    : {FOLD_OUTPUT_FILE}")

    print("\nAll evaluation results are based on actual")
    print("GroupKFold cross-validation experiments.")

    print("=" * 70)


# =================================================
# EXECUTION
# =================================================

if __name__ == "__main__":
    main()
