from pydantic import BaseModel, EmailStr, validator
from typing import Optional


class CustomerCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    dob: Optional[str] = None
    is_active: Optional[bool] = True


class CustomerRead(CustomerCreate):
    id: int

    class Config:
        orm_mode = True


class OrderCreate(BaseModel):
    customer_id: int
    item: str
    amount: float
    status: Optional[str] = None
    created_at: Optional[str] = None

    @validator("amount")
    def amount_must_be_non_negative(cls, v):
        if v < 0:
            raise ValueError("amount must be non-negative")
        return v


class OrderRead(OrderCreate):
    id: int

    class Config:
        orm_mode = True
