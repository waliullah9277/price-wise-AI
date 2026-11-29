
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LaptopListing, Shop
from app.schemas import LaptopResponse
from app.recommendation_service import rank_laptops


router = APIRouter(
    prefix="/api/v1/recommendations",
    tags=["AI Laptop Recommendations"]
)


class RecommendationItem(BaseModel):
    laptop: LaptopResponse
    match_score: float = Field(ge=0, le=100)
    reasons: list[str]


class RecommendationResponse(BaseModel):
    total_recommended: int
    currency: str = "BDT"
    algorithm: str
    results: list[RecommendationItem]


@router.get(
    "",
    response_model=RecommendationResponse
)
def recommend_laptops(
    budget: Decimal = Query(..., gt=0),
    min_ram_gb: int = Query(
        default=8, ge=1, le=256
    ),
    min_storage_gb: int = Query(
        default=256, ge=1, le=8192
    ),
    preferred_brand: str | None = Query(
        default=None, max_length=60
    ),
    preferred_processor: str | None = Query(
        default=None, max_length=100
    ),
    condition: Literal[
        "excellent", "good", "fair"
    ] | None = None,
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
):

    # Step 1: Get approved, available listings
    query = (
        select(LaptopListing)
        .join(
            Shop,
            LaptopListing.shop_id == Shop.id
        )
        .where(
            LaptopListing.status == "approved",
            Shop.status == "approved",
            LaptopListing.stock > 0,
            LaptopListing.asking_price <= budget,
            LaptopListing.ram_gb >= min_ram_gb,
            LaptopListing.storage_gb >= min_storage_gb,
        )
    )

    if condition is not None:
        query = query.where(
            LaptopListing.condition == condition
        )

    # Limit candidate set for the demo
    query = (
        query.order_by(LaptopListing.id.desc())
        .limit(500)
    )

    laptops = db.scalars(query).all()

    # Step 2: Rank matching laptops
    ranked = rank_laptops(
        laptops=laptops,
        budget=budget,
        min_ram_gb=min_ram_gb,
        min_storage_gb=min_storage_gb,
        preferred_brand=preferred_brand,
        preferred_processor=preferred_processor,
        limit=limit,
    )

    # Step 3: Return ranked recommendations
    return {
        "total_recommended": len(ranked),
        "currency": "BDT",
        "algorithm": (
            "TF-IDF + Cosine Similarity + "
            "Specification-Based Ranking"
        ),
        "results": ranked,
    }
