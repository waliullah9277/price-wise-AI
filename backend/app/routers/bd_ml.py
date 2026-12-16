
from typing import Optional, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.bd_ml_service import (
    predict_bd_price,
    load_bd_model_bundle,
)

from app.gemini_service import (
    generate_gemini_deal_summary,
    generate_gemini_chat_response,
)


router = APIRouter(
    prefix="/api/v1/bd-ml",
    tags=["Bangladesh ML"]
)


# -----------------------------------------
# Laptop request schema
# -----------------------------------------

class BangladeshLaptopInput(BaseModel):

    brand: str = Field(
        min_length=1,
        max_length=100
    )

    model_name: str = Field(
        min_length=1,
        max_length=150
    )

    processor_manufacturer: Optional[str] = None
    processor_family: Optional[str] = None
    processor_model: Optional[str] = None

    processor_generation: Optional[float] = Field(
        default=None,
        ge=1,
        le=30
    )

    ram_gb: Optional[float] = Field(
        default=None,
        gt=0,
        le=256
    )

    storage_gb: Optional[float] = Field(
        default=None,
        gt=0,
        le=8192
    )

    condition: Optional[str] = None

    display_size_inches: Optional[float] = Field(
        default=None,
        gt=0,
        le=100
    )

    display_touchscreen: Optional[bool] = None


# -----------------------------------------
# Bulk prediction request
# -----------------------------------------

class BangladeshBulkLaptopInput(BaseModel):

    laptops: list[BangladeshLaptopInput] = Field(
        min_length=1,
        max_length=50
    )


# -----------------------------------------
# Deal analysis request
# -----------------------------------------

class BangladeshDealLaptopInput(
    BangladeshLaptopInput
):

    asking_price_bdt: float = Field(
        gt=0,
        le=10000000
    )


class BangladeshBulkDealInput(BaseModel):

    laptops: list[BangladeshDealLaptopInput] = Field(
        min_length=1,
        max_length=50
    )


# -----------------------------------------
# Gemini AI request
# -----------------------------------------

class GeminiAnalysisInput(BaseModel):

    analysis_data: dict[str, object]


# -----------------------------------------
# Gemini Chat request schemas
# -----------------------------------------

class GeminiChatMessage(BaseModel):

    role: Literal["user", "model"]

    content: str = Field(
        min_length=1,
        max_length=2000
    )


class GeminiChatInput(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=1500
    )

    history: list[GeminiChatMessage] = Field(
        default_factory=list,
        max_length=10
    )

    laptop_context: Optional[dict[str, object]] = None


# -----------------------------------------
# Deal classification
# -----------------------------------------

def classify_deal(
    asking_price_bdt: float,
    predicted_price_bdt: float
):

    if predicted_price_bdt <= 0:
        raise ValueError(
            "Invalid predicted price."
        )

    difference_bdt = (
        asking_price_bdt - predicted_price_bdt
    )

    difference_percentage = (
        difference_bdt / predicted_price_bdt
    ) * 100

    if difference_percentage <= -10:

        category = "Good Deal"

    elif difference_percentage <= 10:

        category = "Fair Price"

    else:

        category = "Overpriced"

    return {
        "asking_price_bdt": round(
            asking_price_bdt, 2
        ),
        "predicted_price_bdt": round(
            predicted_price_bdt, 2
        ),
        "difference_bdt": round(
            difference_bdt, 2
        ),
        "difference_percentage": round(
            difference_percentage, 2
        ),
        "category": category,
        "currency": "BDT",
    }


# -----------------------------------------
# Single prediction endpoint
# -----------------------------------------

@router.post("/predict")
def predict_bangladesh_laptop(
    laptop: BangladeshLaptopInput
):

    try:

        laptop_data = laptop.model_dump()

        result = predict_bd_price(
            laptop_data
        )

        return {
            "success": True,
            "prediction": result,
            "input": laptop_data,
        }

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Bangladesh prediction failed."
        )


# -----------------------------------------
# Bulk prediction endpoint
# -----------------------------------------

@router.post("/predict/bulk")
def predict_bangladesh_laptops_bulk(
    request: BangladeshBulkLaptopInput
):

    try:

        load_bd_model_bundle()

        results = []

        successful = 0
        failed = 0

        for index, laptop in enumerate(
            request.laptops
        ):

            laptop_data = laptop.model_dump()

            try:

                prediction = predict_bd_price(
                    laptop_data
                )

                successful += 1

                results.append({
                    "index": index,
                    "success": True,
                    "input": laptop_data,
                    "prediction": prediction,
                })

            except Exception:

                failed += 1

                results.append({
                    "index": index,
                    "success": False,
                    "input": laptop_data,
                    "error": "Prediction failed.",
                })

        return {
            "success": failed == 0,
            "total": len(request.laptops),
            "successful": successful,
            "failed": failed,
            "currency": "BDT",
            "results": results,
        }

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Bulk prediction failed."
        )


# -----------------------------------------
# Bulk deal analysis endpoint
# -----------------------------------------

@router.post("/analyze-deals")
def analyze_bangladesh_laptop_deals(
    request: BangladeshBulkDealInput
):

    try:

        load_bd_model_bundle()

        results = []

        counts = {
            "Good Deal": 0,
            "Fair Price": 0,
            "Overpriced": 0,
        }

        successful = 0
        failed = 0

        for index, laptop in enumerate(
            request.laptops
        ):

            laptop_data = laptop.model_dump()

            asking_price = laptop_data.pop(
                "asking_price_bdt"
            )

            try:

                prediction = predict_bd_price(
                    laptop_data
                )

                predicted_price = (
                    prediction["predicted_price_bdt"]
                )

                deal_analysis = classify_deal(
                    asking_price,
                    predicted_price
                )

                counts[
                    deal_analysis["category"]
                ] += 1

                successful += 1

                results.append({
                    "index": index,
                    "success": True,
                    "laptop": laptop_data,
                    "deal_analysis": deal_analysis,
                    "model": {
                        "name": prediction["model_name"],
                        "training_records": prediction[
                            "training_records"
                        ],
                    },
                })

            except Exception:

                failed += 1

                results.append({
                    "index": index,
                    "success": False,
                    "laptop": laptop_data,
                    "asking_price_bdt": asking_price,
                    "error": "Deal analysis failed.",
                })

        return {
            "success": failed == 0,
            "total": len(request.laptops),
            "successful": successful,
            "failed": failed,
            "currency": "BDT",
            "threshold_percentage": 10,
            "summary": counts,
            "results": results,
            "note": (
                "Deal categories are indicative estimates "
                "based on a small Bangladesh used-laptop "
                "asking-price dataset. They are not "
                "verified market valuations."
            ),
        }

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Deal analysis failed."
        )


# -----------------------------------------
# Gemini AI deal explanation endpoint
# -----------------------------------------

@router.post("/gemini-analysis")
def analyze_deal_with_gemini(
    request: GeminiAnalysisInput
):

    try:

        summary = generate_gemini_deal_summary(
            request.analysis_data
        )

        return {
            "success": True,
            "provider": "Google Gemini",
            "model": "gemini-3.8-flash",
            "summary": summary,
        }

    except RuntimeError:

        raise HTTPException(
            status_code=502,
            detail="Gemini analysis is temporarily unavailable."
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Gemini analysis failed."
        )



# -----------------------------------------
# Gemini AI Chat endpoint
# -----------------------------------------

@router.post("/chat")
def chat_with_gemini(
    request: GeminiChatInput
):

    try:

        history = [
            message.model_dump()
            for message in request.history
        ]

        answer = generate_gemini_chat_response(
            message=request.message,
            history=history,
            laptop_context=request.laptop_context,
        )

        return {
            "success": True,
            "provider": "Google Gemini",
            "answer": answer,
        }

    except RuntimeError:

        raise HTTPException(
            status_code=502,
            detail="Gemini chat is temporarily unavailable."
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Gemini chat failed."
        )