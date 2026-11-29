
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, DateTime, ForeignKey,
    Numeric, String, Text, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# USER MODEL
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    full_name: Mapped[str] = mapped_column(String(100))

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True
    )

    password_hash: Mapped[str] = mapped_column(String(255))

    role: Mapped[str] = mapped_column(
        String(20), default="buyer"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    shop: Mapped["Shop | None"] = relationship(
        back_populates="seller",
        uselist=False
    )


# SHOP MODEL
class Shop(Base):
    __tablename__ = "shops"

    id: Mapped[int] = mapped_column(primary_key=True)

    seller_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True
    )

    shop_name: Mapped[str] = mapped_column(String(150))

    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), default="pending"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    seller: Mapped["User"] = relationship(
        back_populates="shop"
    )

    laptops: Mapped[list["LaptopListing"]] = relationship(
        back_populates="shop"
    )


# LAPTOP LISTING MODEL
class LaptopListing(Base):
    __tablename__ = "laptop_listings"

    id: Mapped[int] = mapped_column(primary_key=True)

    shop_id: Mapped[int] = mapped_column(
        ForeignKey("shops.id")
    )

    title: Mapped[str] = mapped_column(String(200))
    brand: Mapped[str] = mapped_column(String(100))
    model_name: Mapped[str] = mapped_column(String(150))
    processor: Mapped[str] = mapped_column(String(150))

    ram_gb: Mapped[int]
    storage_gb: Mapped[int]

    gpu: Mapped[str | None] = mapped_column(
        String(150), nullable=True
    )

    condition: Mapped[str] = mapped_column(String(50))

    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    
    image_url: Mapped[str | None] = mapped_column(
        String(300),
        nullable=True
    )

    asking_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2)
    )

    stock: Mapped[int] = mapped_column(default=1)

    status: Mapped[str] = mapped_column(
        String(20), default="pending"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    shop: Mapped["Shop"] = relationship(
        back_populates="laptops"
    )
    
    
