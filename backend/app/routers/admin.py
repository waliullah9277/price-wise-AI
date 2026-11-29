
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Shop
from app.schemas import ShopResponse
from app.security import require_roles


router = APIRouter(
    prefix="/api/v1/admin",
    tags=["Admin"]
)


# View pending shops
@router.get(
    "/shops/pending",
    response_model=list[ShopResponse]
)
def get_pending_shops(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    shops = db.scalars(
        select(Shop).where(
            Shop.status == "pending"
        )
    ).all()

    return shops


# Approve a seller shop
@router.patch(
    "/shops/{shop_id}/approve",
    response_model=ShopResponse
)
def approve_shop(
    shop_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    shop = db.get(Shop, shop_id)

    if not shop:
        raise HTTPException(
            status_code=404,
            detail="Shop not found"
        )

    shop.status = "approved"

    db.commit()
    db.refresh(shop)

    return shop



from app.models import LaptopListing
from app.schemas import LaptopResponse


# 1. Get Pending Laptop Listings
@router.get(
    "/laptops/pending",
    response_model=list[LaptopResponse]
)
def get_pending_laptops(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):

    return db.scalars(
        select(LaptopListing)
        .where(LaptopListing.status == "pending")
        .order_by(LaptopListing.id.desc())
    ).all()


# 2. Approve Laptop
@router.patch(
    "/laptops/{laptop_id}/approve",
    response_model=LaptopResponse
)
def approve_laptop(
    laptop_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):

    laptop = db.get(LaptopListing, laptop_id)

    if laptop is None:
        raise HTTPException(
            status_code=404,
            detail="Laptop not found"
        )

    shop = db.get(Shop, laptop.shop_id)

    if shop is None or shop.status != "approved":
        raise HTTPException(
            status_code=403,
            detail="Seller shop is not approved"
        )

    if laptop.status != "pending":
        raise HTTPException(
            status_code=409,
            detail="Laptop is not pending"
        )

    laptop.status = "approved"

    db.commit()
    db.refresh(laptop)

    return laptop


# 3. Reject Laptop
@router.patch(
    "/laptops/{laptop_id}/reject",
    response_model=LaptopResponse
)
def reject_laptop(
    laptop_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin")),
):

    laptop = db.get(LaptopListing, laptop_id)

    if laptop is None:
        raise HTTPException(
            status_code=404,
            detail="Laptop not found"
        )

    if laptop.status != "pending":
        raise HTTPException(
            status_code=409,
            detail="Laptop is not pending"
        )

    laptop.status = "rejected"

    db.commit()
    db.refresh(laptop)

    return laptop
