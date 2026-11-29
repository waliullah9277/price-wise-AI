
from pathlib import Path

import joblib
import pandas as pd


ML_DIR = Path(__file__).resolve().parents[1]

model_bundle = joblib.load(
    ML_DIR / "models" / "price_model.joblib"
)

model = model_bundle["model"]

# Example input
laptop = pd.DataFrame([{
    "Brand": "Dell",
    "Processor": "Intel Core i5",
    "GPU": "Intel HD Graphics",
    "Condition": "Used",
    "Ram Size (GB)": 16,
    "SSD Capacity (GB)": 512,
}])

predicted_price = model.predict(laptop)[0]

print("\n=== PRICEWISE AI PREDICTION ===")
print("Brand: Dell")
print("Processor: Intel Core i5")
print("RAM: 16 GB")
print("SSD: 512 GB")
print("Condition: Used")
print(f"Estimated Price: ${predicted_price:.2f}")
print("Currency: USD")
