
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Shop
from app.schemas import ShopCreate, ShopResponse
from app.security import require_roles


router = APIRouter(
    prefix="/api/v1/seller",
    tags=["Seller"]
)


# Seller creates a shop
@router.post(
    "/shop",
    response_model=ShopResponse,
    status_code=201
)
def create_shop(
    data: ShopCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("seller"))
):

    existing_shop = db.scalar(
        select(Shop).where(
            Shop.seller_id == current_user.id
        )
    )

    if existing_shop:
        raise HTTPException(
            status_code=409,
            detail="You already have a shop"
        )

    shop_name = data.shop_name.strip()

    if len(shop_name) < 3:
        raise HTTPException(
            status_code=422,
            detail="Shop name must have at least 3 characters"
        )

    new_shop = Shop(
        seller_id=current_user.id,
        shop_name=shop_name,
        description=data.description,
        status="pending"
    )

    db.add(new_shop)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Shop already exists"
        )

    db.refresh(new_shop)
    return new_shop


# Seller views their shop
@router.get(
    "/shop",
    response_model=ShopResponse
)
def get_my_shop(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("seller"))
):

    shop = db.scalar(
        select(Shop).where(
            Shop.seller_id == current_user.id
        )
    )

    if not shop:
        raise HTTPException(
            status_code=404,
            detail="Shop not found"
        )

    return shop
