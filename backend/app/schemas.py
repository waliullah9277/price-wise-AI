
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
)


# User Registration Request
class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: Literal["buyer", "seller"] = "buyer"


# Safe User Response
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


# Login Token Response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Seller Shop Registration
class ShopCreate(BaseModel):
    shop_name: str = Field(min_length=3, max_length=150)
    description: str | None = None


# Seller Shop Response
class ShopResponse(BaseModel):
    id: int
    seller_id: int
    shop_name: str
    description: str | None
    status: str

    model_config = ConfigDict(from_attributes=True)



from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# Common laptop fields
class LaptopBase(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    brand: str = Field(min_length=2, max_length=100)
    model_name: str = Field(min_length=2, max_length=150)
    processor: str = Field(min_length=2, max_length=150)

    ram_gb: int = Field(gt=0, le=256)
    storage_gb: int = Field(gt=0, le=8192)

    gpu: str | None = Field(default=None, max_length=150)

    condition: Literal["excellent", "good", "fair"]

    description: str | None = Field(
        default=None, max_length=2000
    )

    asking_price: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    stock: int = Field(default=1, ge=0, le=1000)


# Create laptop request
class LaptopCreate(LaptopBase):
    pass


# Update laptop request
class LaptopUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=5)
    brand: str | None = Field(default=None, min_length=2)
    model_name: str | None = Field(default=None, min_length=2)
    processor: str | None = Field(default=None, min_length=2)

    ram_gb: int | None = Field(default=None, gt=0)
    storage_gb: int | None = Field(default=None, gt=0)

    gpu: str | None = None
    condition: Literal["excellent", "good", "fair"] | None = None
    description: str | None = None

    asking_price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    stock: int | None = Field(default=None, ge=0)


# Laptop response
class LaptopResponse(LaptopBase):
    id: int
    shop_id: int
    image_url: str | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
