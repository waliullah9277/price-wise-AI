from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd


# -----------------------------------------
# Project paths
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "ml"
    / "models"
    / "bangladesh_used_laptop_price_model.joblib"
)


# -----------------------------------------
# Load Bangladesh model
# -----------------------------------------

@lru_cache(maxsize=1)
def load_bd_model_bundle():

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Bangladesh model not found: {MODEL_PATH}"
        )

    bundle = joblib.load(MODEL_PATH)

    required_keys = {
        "model",
        "model_name",
        "features",
        "currency",
        "target",
    }

    if not required_keys.issubset(bundle):
        raise ValueError(
            "Invalid Bangladesh model bundle."
        )

    if bundle["currency"] != "BDT":
        raise ValueError(
            "Expected a Bangladesh BDT model."
        )

    if bundle["target"] != "asking_price_bdt":
        raise ValueError(
            "Unexpected model target."
        )

    return bundle


# -----------------------------------------
# Predict laptop price
# -----------------------------------------

def predict_bd_price(laptop_data: dict):

    bundle = load_bd_model_bundle()

    feature_columns = bundle["features"]

    # Create one-row DataFrame using the exact
    # feature order used during model training.
    input_df = pd.DataFrame(
        [laptop_data],
        columns=feature_columns
    )

    # Predict estimated asking price
    prediction = bundle["model"].predict(
        input_df
    )[0]

    return {
        "predicted_price_bdt": round(
            float(prediction), 2
        ),
        "currency": "BDT",
        "model_name": bundle["model_name"],
        "training_records": bundle["training_records"],
        "note": (
            "Estimated asking price based on a small "
            "Bangladesh used-laptop listing dataset. "
            "This is not a verified selling price."
        ),
    }