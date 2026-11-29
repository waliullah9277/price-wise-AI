
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LaptopListing, Shop
from app.schemas import LaptopResponse


router = APIRouter(
    prefix="/api/v1/laptops",
    tags=["Public Marketplace"]
)


# 1. Browse and filter laptops
@router.get(
    "",
    response_model=list[LaptopResponse]
)
def browse_laptops(
    search: str | None = Query(
        default=None, max_length=100
    ),
    brand: str | None = None,
    condition: Literal[
        "excellent", "good", "fair"
    ] | None = None,
    ram_gb: int | None = Query(default=None, gt=0),
    min_price: Decimal | None = Query(
        default=None, ge=0
    ),
    max_price: Decimal | None = Query(
        default=None, ge=0
    ),
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):

    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        raise HTTPException(
            status_code=422,
            detail="Minimum price exceeds maximum"
        )

    query = (
        select(LaptopListing)
        .join(Shop)
        .where(
            LaptopListing.status == "approved",
            Shop.status == "approved",
            LaptopListing.stock > 0
        )
    )

    if search and search.strip():
        keyword = f"%{search.strip()}%"

        query = query.where(
            or_(
                LaptopListing.title.ilike(keyword),
                LaptopListing.brand.ilike(keyword),
                LaptopListing.model_name.ilike(keyword),
                LaptopListing.processor.ilike(keyword)
            )
        )

    if brand:
        query = query.where(
            LaptopListing.brand.ilike(brand)
        )

    if condition:
        query = query.where(
            LaptopListing.condition == condition
        )

    if ram_gb:
        query = query.where(
            LaptopListing.ram_gb == ram_gb
        )

    if min_price is not None:
        query = query.where(
            LaptopListing.asking_price >= min_price
        )

    if max_price is not None:
        query = query.where(
            LaptopListing.asking_price <= max_price
        )

    query = (
        query.order_by(LaptopListing.id.desc())
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(query).all()


# 2. Single laptop details
@router.get(
    "/{laptop_id}",
    response_model=LaptopResponse
)
def get_laptop_details(
    laptop_id: int,
    db: Session = Depends(get_db),
):

    laptop = db.scalar(
        select(LaptopListing)
        .join(Shop)
        .where(
            LaptopListing.id == laptop_id,
            LaptopListing.status == "approved",
            Shop.status == "approved",
            LaptopListing.stock > 0
        )
    )

    if laptop is None:
        raise HTTPException(
            status_code=404,
            detail="Laptop not found or unavailable"
        )

    return laptop
