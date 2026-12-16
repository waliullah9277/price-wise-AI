
import joblib
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone

from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline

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

MODEL_DIR = BASE_DIR / "models"

MODEL_FILE = (
    MODEL_DIR
    / "bangladesh_used_laptop_price_model.joblib"
)


# -----------------------------------------
# Configuration
# -----------------------------------------

TARGET_COLUMN = "asking_price_bdt"

MODEL_NAME = "Random Forest"

RANDOM_STATE = 42


# -----------------------------------------
# Main training function
# -----------------------------------------

def main():

    print("\nPRICEWISE AI - BANGLADESH MODEL TRAINING")
    print("=" * 60)

    # Load dataset
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    print("Dataset loaded successfully!")
    print("--------------------------------")

    print("Total records:", len(df))
    print("Input features:", len(FEATURE_COLUMNS))

    # Validate columns
    required_columns = (
        FEATURE_COLUMNS + [TARGET_COLUMN]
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

    # Prepare features and target
    X = df[FEATURE_COLUMNS].copy()

    y = pd.to_numeric(
        df[TARGET_COLUMN],
        errors="coerce"
    )

    if y.isnull().any() or (y <= 0).any():
        raise ValueError(
            "Invalid target prices found!"
        )

    # -----------------------------------------
    # Define final Random Forest model
    # -----------------------------------------

    random_forest = RandomForestRegressor(
        n_estimators=200,
        max_depth=5,
        min_samples_leaf=2,
        max_features=0.8,
        random_state=RANDOM_STATE,
        n_jobs=-1
    )

    # -----------------------------------------
    # Complete ML pipeline
    # -----------------------------------------

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", random_forest),
        ]
    )

    # -----------------------------------------
    # Train on the complete dataset
    # -----------------------------------------

    print("\nTraining final model...")

    pipeline.fit(X, y)

    print("Training completed!")

    # -----------------------------------------
    # Create model bundle
    # -----------------------------------------

    model_bundle = {

        "model": pipeline,

        "model_name": MODEL_NAME,

        "features": FEATURE_COLUMNS,

        "currency": "BDT",

        "target": TARGET_COLUMN,

        "training_records": len(df),

        "unique_laptop_models": int(
            df["model_name"].nunique()
        ),

        "random_state": RANDOM_STATE,

        "trained_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "evaluation_reference": (
            "5-fold GroupKFold evaluation"
        ),

        "dataset": (
            "bangladesh_used_laptops_features.csv"
        ),
    }

    # -----------------------------------------
    # Save model
    # -----------------------------------------

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        model_bundle,
        MODEL_FILE
    )

    # -----------------------------------------
    # Validate saved model
    # -----------------------------------------

    loaded_bundle = joblib.load(
        MODEL_FILE
    )

    loaded_model = loaded_bundle["model"]

    sample_prediction = loaded_model.predict(
        X.iloc[[0]]
    )[0]

    print("\nMODEL TRAINING SUMMARY")
    print("=" * 60)

    print("Model:", MODEL_NAME)

    print("Currency: BDT")

    print("Training records:", len(df))

    print(
        "Unique laptop models:",
        df["model_name"].nunique()
    )

    print(
        "Sample actual price: BDT",
        f"{y.iloc[0]:,.2f}"
    )

    print(
        "Sample predicted price: BDT",
        f"{sample_prediction:,.2f}"
    )

    print("\nSaved model:")
    print(MODEL_FILE)

    print("\nModel loaded and prediction tested successfully!")

    print("\nFinal Bangladesh model is ready!")


if __name__ == "__main__":
    main()
