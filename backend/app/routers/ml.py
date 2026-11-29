
import math

import pandas as pd

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.ml_service import (
    load_model_bundle,
    get_model_categories,
    get_model_mae,
)


router = APIRouter(
    prefix="/api/v1/ml",
    tags=["Machine Learning"]
)


# ==============================
# 1. Prediction Input Schema
# ==============================

class LaptopPredictionInput(BaseModel):

    brand: str = Field(min_length=1)
    processor: str = Field(min_length=1)
    gpu: str = Field(min_length=1)
    condition: str = Field(min_length=1)

    ram_gb: int = Field(gt=0, le=256)
    storage_gb: int = Field(gt=0, le=8192)

    seller_asking_price_usd: float | None = Field(
        default=None,
        gt=0,
        allow_inf_nan=False,
    )

    @field_validator(
        "brand",
        "processor",
        "gpu",
        "condition",
    )
    @classmethod
    def clean_text(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty")

        return value


# ==============================
# 2. Get ML Model
# ==============================

def get_ready_model():

    try:
        return load_model_bundle()

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="ML model not found. Train the model first."
        )


# ==============================
# 3. Available Model Options
# ==============================

@router.get("/options")
def model_options():

    bundle = get_ready_model()

    return {
        "model_name": bundle["model_name"],
        "currency": bundle["currency"],
        "features": bundle["features"],
        "categories": get_model_categories(bundle),
    }


# ==============================
# 4. Predict Laptop Price
# ==============================

@router.post("/predict")
def predict_laptop_price(
    data: LaptopPredictionInput,
):

    bundle = get_ready_model()

    if bundle["currency"] != "USD":
        raise HTTPException(
            status_code=503,
            detail="This endpoint expects a USD model."
        )

    categories = get_model_categories(bundle)

    # Map API fields to training columns
    requested_categories = {
        "Brand": data.brand,
        "Processor": data.processor,
        "GPU": data.gpu,
        "Condition": data.condition,
    }

    normalized = {}

    # Reject categories not seen during training
    for column, submitted in requested_categories.items():

        allowed = categories[column]

        matched = next(
            (
                value for value in allowed
                if value.casefold() == submitted.casefold()
            ),
            None
        )

        if matched is None:
            raise HTTPException(
                status_code=422,
                detail={
                    "message": f"Unsupported {column} value",
                    "submitted": submitted,
                    "hint": "Check GET /api/v1/ml/options",
                }
            )

        normalized[column] = matched

    # Create same input structure used in training
    laptop_data = pd.DataFrame([{
        "Brand": normalized["Brand"],
        "Processor": normalized["Processor"],
        "GPU": normalized["GPU"],
        "Condition": normalized["Condition"],
        "Ram Size (GB)": data.ram_gb,
        "SSD Capacity (GB)": data.storage_gb,
    }])

    model = bundle["model"]

    prediction = float(
        model.predict(
            laptop_data[bundle["features"]]
        )[0]
    )

    if not math.isfinite(prediction) or prediction <= 0:
        raise HTTPException(
            status_code=503,
            detail="Model produced an invalid price."
        )

    model_name = bundle["model_name"]

    # Reported MAE from previous model comparison
    mae = get_model_mae(model_name)

    result = {
        "model_name": model_name,
        "predicted_price_usd": round(prediction, 2),
        "currency": "USD",
        "model_mae_usd": mae,
        "seller_asking_price_usd": None,
        "difference_usd": None,
        "difference_percent": None,
        "deal_status": None,
        "fair_band_usd": None,
        "note": (
            "Prototype estimate based on eBay data. "
            "Not a verified Bangladesh market price."
        )
    }

    # Optional fair deal comparison
    if data.seller_asking_price_usd is not None:

        asking_price = data.seller_asking_price_usd

        difference = asking_price - prediction

        difference_percent = (
            difference / prediction
        ) * 100

        # Illustrative heuristic, not a confidence interval
        fair_band = max(
            prediction * 0.10,
            mae if mae is not None else 0.0,
        )

        if difference < -fair_band:
            deal_status = "Potential Good Deal"

        elif difference > fair_band:
            deal_status = "Potentially Overpriced"

        else:
            deal_status = "Within Estimated Fair Band"

        result.update({
            "seller_asking_price_usd": round(
                asking_price, 2
            ),
            "difference_usd": round(
                difference, 2
            ),
            "difference_percent": round(
                difference_percent, 2
            ),
            "deal_status": deal_status,
            "fair_band_usd": round(fair_band, 2),
            "note": (
                "Deal status is a demo heuristic, not "
                "a verified market valuation. "
                "The MAE is from preliminary evaluation."
            )
        })

    return result
