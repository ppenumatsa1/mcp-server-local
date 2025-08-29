from sqlmodel import SQLModel, Field, create_engine, Session, select
from typing import Optional, List

DATABASE_URL = "sqlite:///./customer_demo.db"
engine = create_engine(DATABASE_URL, echo=False)


class CustomerBase(SQLModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    dob: Optional[str] = None
    is_active: Optional[bool] = True


class Customer(CustomerBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class CustomerCreate(CustomerBase):
    pass


class CustomerRead(CustomerBase):
    id: int


class OrderBase(SQLModel):
    customer_id: int
    item: str
    amount: float
    status: Optional[str] = None
    created_at: Optional[str] = None


class Order(OrderBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class OrderCreate(OrderBase):
    pass


class OrderRead(OrderBase):
    id: int
    pass


def create_db_and_tables():
    """Drop and recreate tables for schema change and seed initial data."""
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)

    # Seed initial data for testing
    from backend.app.db.seed_data import seed_initial_data

    seed_initial_data()


def get_session():
    return Session(engine)


"""
This module defines the SQLModel models and DB utilities only.
Business logic / CRUD helpers were moved to `app.services`.
"""
