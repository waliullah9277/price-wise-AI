
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Saved ML files
MODEL_PATH = (
    PROJECT_ROOT / "ml" / "models" / "price_model.joblib"
)

REPORT_PATH = (
    PROJECT_ROOT / "ml" / "reports" / "model_comparison.csv"
)

CATEGORICAL_COLUMNS = [
    "Brand",
    "Processor",
    "GPU",
    "Condition",
]


# Load trained model once and reuse it
@lru_cache(maxsize=1)
def load_model_bundle():

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Trained ML model not found: {MODEL_PATH}"
        )

    bundle = joblib.load(MODEL_PATH)

    required_keys = {
        "model",
        "model_name",
        "features",
        "currency",
    }

    if not required_keys.issubset(bundle):
        raise ValueError("Invalid model bundle")

    return bundle


# Read categories learned during training
def get_model_categories(bundle):

    pipeline = bundle["model"]

    preprocessor = pipeline.named_steps["preprocessing"]

    categorical_pipeline = (
        preprocessor.named_transformers_["categorical"]
    )

    encoder = categorical_pipeline.named_steps["encoder"]

    categories = {}

    for column, values in zip(
        CATEGORICAL_COLUMNS,
        encoder.categories_,
    ):
        categories[column] = sorted(
            str(value) for value in values
        )

    return categories


# Read model evaluation MAE
def get_model_mae(model_name: str):

    if not REPORT_PATH.is_file():
        return None

    report = pd.read_csv(REPORT_PATH)

    if not {"Model", "MAE"}.issubset(report.columns):
        return None

    matched = report.loc[
        report["Model"] == model_name,
        "MAE"
    ]

    if matched.empty:
        return None

    return float(matched.iloc[0])
