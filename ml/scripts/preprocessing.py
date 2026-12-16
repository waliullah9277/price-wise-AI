
import pandas as pd

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# -----------------------------------------
# Project paths
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "bangladesh_used_laptops_features.csv"
)


# -----------------------------------------
# Feature configuration
# -----------------------------------------

NUMERICAL_FEATURES = [
    "processor_generation",
    "ram_gb",
    "storage_gb",
    "display_size_inches",
]

CATEGORICAL_FEATURES = [
    "brand",
    "model_name",
    "processor_manufacturer",
    "processor_family",
    "processor_model",
    "condition",
    "display_touchscreen",
]

FEATURE_COLUMNS = (
    NUMERICAL_FEATURES
    + CATEGORICAL_FEATURES
)


# -----------------------------------------
# Numerical preprocessing
# -----------------------------------------

numerical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                add_indicator=True
            )
        ),
        (
            "scaler",
            StandardScaler()
        ),
    ]
)


# -----------------------------------------
# Categorical preprocessing
# -----------------------------------------

categorical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(
                strategy="most_frequent"
            )
        ),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            ),
        ),
    ]
)


# -----------------------------------------
# Combined preprocessing
# -----------------------------------------

preprocessor = ColumnTransformer(
    transformers=[
        (
            "numerical",
            numerical_pipeline,
            NUMERICAL_FEATURES
        ),
        (
            "categorical",
            categorical_pipeline,
            CATEGORICAL_FEATURES
        ),
    ],
    remainder="drop"
)


# -----------------------------------------
# Test preprocessing independently
# -----------------------------------------

def main():

    print("\nPRICEWISE AI - PREPROCESSING VALIDATION")
    print("=" * 55)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Feature dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    # Check required columns
    missing_columns = [
        column
        for column in FEATURE_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing features: {missing_columns}"
        )

    X = df[FEATURE_COLUMNS].copy()

    print("Original feature shape:", X.shape)

    # Fit and transform for independent pipeline testing only.
    # Actual evaluation must fit preprocessing within
    # each training fold through sklearn Pipeline.

    X_transformed = preprocessor.fit_transform(X)

    # Check transformed data
    if hasattr(X_transformed, "toarray"):
        transformed_values = X_transformed.data
    else:
        transformed_values = X_transformed

    missing_after = pd.isna(
        transformed_values
    ).sum()

    if missing_after > 0:
        raise ValueError(
            "Missing values remain after preprocessing!"
        )

    print("\nPREPROCESSING COMPLETED")
    print("=" * 55)

    print("Original records:", X.shape[0])
    print("Original features:", X.shape[1])

    print(
        "Transformed feature shape:",
        X_transformed.shape
    )

    print(
        "Missing values after preprocessing:",
        missing_after
    )

    print("\nNumerical features:")
    for column in NUMERICAL_FEATURES:
        print("-", column)

    print("\nCategorical features:")
    for column in CATEGORICAL_FEATURES:
        print("-", column)

    print("\nNumerical pipeline:")
    print("1. Median imputation")
    print("2. Missing-value indicators")
    print("3. StandardScaler")

    print("\nCategorical pipeline:")
    print("1. Most frequent imputation")
    print("2. OneHotEncoder")

    print("\nUnknown categories:")
    print("Handled using handle_unknown='ignore'")

    print("\nOutput:")
    print("Preprocessing validation successful!")


if __name__ == "__main__":
    main()
