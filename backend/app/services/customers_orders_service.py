from typing import List, Optional
from ..core.schemas import CustomerCreate, OrderCreate
from ..db.models import Customer, Order
from ..db import models
from sqlmodel import select
from ..core.logging import log_info, log_error


def create_customer(data: CustomerCreate) -> Customer:
    # Create and persist a new Customer from validated input

    customer = Customer(
        name=data.name,
        email=data.email,
        phone=data.phone,
        address=data.address,
        dob=data.dob,
        is_active=data.is_active,
    )
    try:
        with models.get_session() as s:
            s.add(customer)
            s.commit()
            s.refresh(customer)
            log_info(f"Customer created: {customer.id}")
            return customer
    except Exception as e:
        log_error("Failed to create customer", e)
        raise


def list_customers() -> List[Customer]:
    # Return all customers from the database

    try:
        with models.get_session() as s:
            result = s.exec(select(Customer)).all()
            log_info(f"Fetched {len(result)} customers.")
            return result
    except Exception as e:
        log_error("Failed to list customers", e)
        raise


def get_customer(customer_id: int) -> Optional[Customer]:
    # Retrieve a single customer by ID

    try:
        with models.get_session() as s:
            customer = s.get(Customer, customer_id)
            if customer:
                log_info(f"Fetched customer: {customer_id}")
            else:
                log_error(f"Customer not found: {customer_id}")
            return customer
    except Exception as e:
        log_error("Failed to get customer", e)
        raise


def create_order(data: OrderCreate) -> Order:

    # ensure customer exists
    if not get_customer(data.customer_id):
        log_error(f"Invalid customer_id for order: {data.customer_id}")
        raise ValueError("Invalid customer_id")
    # Create and persist a new Order linked to a customer
    order = Order(
        customer_id=data.customer_id,
        item=data.item,
        amount=data.amount,
        status=data.status,
        created_at=data.created_at,
    )
    try:
        with models.get_session() as s:
            s.add(order)
            s.commit()
            s.refresh(order)
            log_info(f"Order created: {order.id} for customer {order.customer_id}")
            return order
    except Exception as e:
        log_error("Failed to create order", e)
        raise


# MCP tool: search_customers
def search_customers(q: Optional[str] = None, limit: int = 25) -> List[Customer]:
    # Search customers by name, capped at 25

    try:
        with models.get_session() as s:
            stmt = select(Customer)
            if q:
                stmt = stmt.where(Customer.name.contains(q))
            result = s.exec(stmt.limit(limit)).all()
            log_info(f"Searched customers with query '{q}', found {len(result)}.")
            return result
    except Exception as e:
        log_error("Failed to search customers", e)
        raise


# MCP tool: list_orders_for_customer
def list_orders_for_customer(customer_id: int, limit: int = 25) -> List[Order]:
    # Return orders belonging to a specific customer, capped at 25

    try:
        with models.get_session() as s:
            result = s.exec(
                select(Order).where(Order.customer_id == customer_id).limit(limit)
            ).all()
            log_info(f"Listed {len(result)} orders for customer {customer_id}.")
            return result
    except Exception as e:
        log_error(f"Failed to list orders for customer {customer_id}", e)
        raise
