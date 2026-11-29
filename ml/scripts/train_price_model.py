
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.base import clone


# 1. Project paths
ML_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ML_DIR / "data" / "raw" / "ebay_data_clean.csv"
MODEL_DIR = ML_DIR / "models"
REPORT_DIR = ML_DIR / "reports"

MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


# 2. Load dataset
df = pd.read_csv(DATA_PATH)
df.columns = df.columns.str.strip()

print("\n=== DATASET OVERVIEW ===")
print("Original Shape:", df.shape)
print("\nCondition Distribution:")
print(df["Condition"].value_counts(dropna=False))
print("\nMissing Values:")
print(df.isnull().sum())


# 3. Select features
categorical_features = [
    "Brand",
    "Processor",
    "GPU",
    "Condition",
]

numerical_features = [
    "Ram Size (GB)",
    "SSD Capacity (GB)",
]

features = categorical_features + numerical_features
target = "Price ($)"

# 4. Data cleaning
df["Condition"] = df["Condition"].astype("string").str.strip()

# Exclude new and open-box records
used_mask = df["Condition"].str.contains(
    r"used|refurbish|very good|good|acceptable",
    case=False,
    regex=True,
    na=False,
)

df = df.loc[used_mask].copy()

# Convert price to number
df[target] = pd.to_numeric(
    df[target]
    .astype(str)
    .str.replace(r"[$,]", "", regex=True),
    errors="coerce",
)

for col in numerical_features:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove invalid target values
df = df.dropna(subset=[target])
df = df[df[target] > 0]

# Remove repeated identical records
df = df.drop_duplicates(subset=features + [target])

print("\n=== CLEANED DATASET ===")
print("Filtered Shape:", df.shape)
print("Conditions:", df["Condition"].unique())
print("\nSelected Columns:")
print(df[features + [target]].head())

if len(df) < 30:
    raise ValueError(
        "Too few eligible records for meaningful training."
    )


# 5. Define X and y
X = df[features]
y = df[target]


# 6. Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
)


# 7. Preprocessing
numeric_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore")),
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_transformer, numerical_features),
    ("categorical", categorical_transformer, categorical_features),
])


# 8. Regression algorithms
algorithms = {
    "Linear Regression": LinearRegression(),

    "Decision Tree": DecisionTreeRegressor(
        max_depth=6,
        min_samples_leaf=3,
        random_state=42,
    ),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    ),
}


# 9. Train and evaluate
results = []
trained_models = {}

for name, algorithm in algorithms.items():

    pipeline = Pipeline([
        ("preprocessing", clone(preprocessor)),
        ("regressor", algorithm),
    ])

    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    mse = mean_squared_error(y_test, predictions)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, predictions)

    results.append({
        "Model": name,
        "MAE": round(float(mae), 4),
        "MSE": round(float(mse), 4),
        "RMSE": round(float(rmse), 4),
        "R2": round(float(r2), 4),
    })

    trained_models[name] = pipeline


# 10. Model comparison
results_df = pd.DataFrame(results)
results_df = results_df.sort_values("MAE")

print("\n=== MODEL COMPARISON ===")
print(results_df.to_string(index=False))

results_df.to_csv(
    REPORT_DIR / "model_comparison.csv",
    index=False,
)


# 11. Save best-performing model
best_model_name = results_df.iloc[0]["Model"]
best_model = trained_models[best_model_name]

model_bundle = {
    "model": best_model,
    "model_name": best_model_name,
    "features": features,
    "currency": "USD",
    "source": "eBay laptop listing dataset",
}

joblib.dump(
    model_bundle,
    MODEL_DIR / "price_model.joblib",
)

print("\nBest Model:", best_model_name)
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))
print("Model saved successfully!")
