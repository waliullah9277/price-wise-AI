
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
