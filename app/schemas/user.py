from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.schemas.address import AddressResponse
from app.schemas.order import OrderResponse


class UserResponse(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    mobile_number: Optional[str] = None
    role: str = "customer"
    is_active: bool
    is_email_verified: Optional[bool] = False
    is_deleted: bool = False
    country_code: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserDetailResponse(UserResponse):
    addresses: List[AddressResponse] = Field(default_factory=list)
    orders: List[OrderResponse] = Field(default_factory=list)


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    country_code: Optional[str] = None
    current_password: Optional[str] = Field(None, min_length=6)
    new_password: Optional[str] = Field(None, min_length=6, max_length=128)


class AdminUserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    mobile_number: Optional[str] = Field(None, max_length=30)
    country_code: Optional[str] = Field(None, max_length=25)
    is_active: Optional[bool] = None
    is_email_verified: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=6, max_length=128)

    @field_validator("country_code", mode="before")
    @classmethod
    def normalize_country_code(cls, v: Optional[str]) -> Optional[str]:
        if isinstance(v, str):
            stripped = v.strip().upper()
            return stripped if stripped else None
        return v

    @field_validator("mobile_number", mode="before")
    @classmethod
    def normalize_mobile_number(cls, v: Optional[str]) -> Optional[str]:
        if isinstance(v, str):
            stripped = v.strip()
            return stripped if stripped else None
        return v
