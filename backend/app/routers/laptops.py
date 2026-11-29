
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)

from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LaptopListing, Shop, User
from app.schemas import (
    LaptopCreate,
    LaptopUpdate,
    LaptopResponse,
)
from app.security import require_roles


router = APIRouter(
    prefix="/api/v1/seller/laptops",
    tags=["Seller Laptop Management"]
)

UPLOAD_DIR = (
    Path(__file__).resolve().parents[2]
    / "uploads"
    / "laptops"
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_IMAGE_BYTES = 5 * 1024 * 1024


# Check that laptop belongs to logged-in seller
def get_owned_laptop(
    laptop_id: int,
    user: User,
    db: Session,
) -> LaptopListing:

    laptop = db.scalar(
        select(LaptopListing)
        .join(Shop)
        .where(
            LaptopListing.id == laptop_id,
            Shop.seller_id == user.id
        )
    )

    if laptop is None:
        raise HTTPException(
            status_code=404,
            detail="Laptop not found"
        )

    return laptop


def remove_image(image_url: str | None):
    if image_url and image_url.startswith(
        "/uploads/laptops/"
    ):
        image_path = UPLOAD_DIR / Path(image_url).name

        try:
            image_path.unlink(missing_ok=True)
        except OSError:
            pass


# 1. Add Laptop
@router.post(
    "",
    response_model=LaptopResponse,
    status_code=201
)
def create_laptop(
    data: LaptopCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("seller")),
):

    shop = db.scalar(
        select(Shop).where(Shop.seller_id == user.id)
    )

    if shop is None:
        raise HTTPException(
            status_code=404,
            detail="Create a shop first"
        )

    if shop.status != "approved":
        raise HTTPException(
            status_code=403,
            detail="Your shop is not approved"
        )

    laptop = LaptopListing(
        **data.model_dump(),
        shop_id=shop.id,
        status="pending"
    )

    db.add(laptop)
    db.commit()
    db.refresh(laptop)

    return laptop


# 2. View My Laptops
@router.get(
    "",
    response_model=list[LaptopResponse]
)
def get_my_laptops(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("seller")),
):

    return db.scalars(
        select(LaptopListing)
        .join(Shop)
        .where(Shop.seller_id == user.id)
        .order_by(LaptopListing.id.desc())
    ).all()


# 3. Update Laptop
@router.patch(
    "/{laptop_id}",
    response_model=LaptopResponse
)
def update_laptop(
    laptop_id: int,
    data: LaptopUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("seller")),
):

    laptop = get_owned_laptop(laptop_id, user, db)

    updates = data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    for field, value in updates.items():
        setattr(laptop, field, value)

    if updates:
        laptop.status = "pending"
        db.commit()
        db.refresh(laptop)

    return laptop


# 4. Upload Laptop Image
@router.post(
    "/{laptop_id}/image",
    response_model=LaptopResponse
)
def upload_laptop_image(
    laptop_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("seller")),
):

    laptop = get_owned_laptop(laptop_id, user, db)

    try:
        content = file.file.read(MAX_IMAGE_BYTES + 1)
    finally:
        file.file.close()

    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Maximum image size is 5 MB"
        )

    filename = f"{uuid4().hex}.jpg"
    saved_path = UPLOAD_DIR / filename

    try:
        with Image.open(BytesIO(content)) as image:

            if image.format not in (
                "JPEG", "PNG", "WEBP"
            ):
                raise ValueError("Unsupported image")

            if image.width * image.height > 16000000:
                raise ValueError("Image dimensions too large")

            image = ImageOps.exif_transpose(image)
            image = image.convert("RGB")
            image.thumbnail((1600, 1600))

            image.save(
                saved_path,
                format="JPEG",
                quality=85
            )

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
    ):
        saved_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail="Invalid image. Use JPG, PNG or WEBP"
        )

    old_image = laptop.image_url

    laptop.image_url = (
        f"/uploads/laptops/{filename}"
    )

    laptop.status = "pending"

    try:
        db.commit()
    except Exception:
        db.rollback()
        saved_path.unlink(missing_ok=True)
        raise

    db.refresh(laptop)
    remove_image(old_image)

    return laptop


# 5. Delete Laptop
@router.delete("/{laptop_id}")
def delete_laptop(
    laptop_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("seller")),
):

    laptop = get_owned_laptop(laptop_id, user, db)

    old_image = laptop.image_url

    db.delete(laptop)
    db.commit()

    remove_image(old_image)

    return {
        "message": "Laptop deleted successfully"
    }
