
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
