from fastapi import APIRouter, HTTPException
from typing import List, Optional
from ..services.customers_orders_service import (
    create_customer as svc_create_customer,
    list_customers as svc_list_customers,
    get_customer as svc_get_customer,
    create_order as svc_create_order,
    list_orders_for_customer as svc_list_orders_for_customer,
    search_customers as svc_search_customers,
)
from ..core.schemas import CustomerCreate, CustomerRead, OrderCreate, OrderRead
from ..core.logging import log_info, log_error

router = APIRouter()


# MCP tool: search_customers
@router.get("/search", response_model=List[CustomerRead])
def search_customers(q: Optional[str] = None, limit: int = 25):
    # Search customers by name
    log_info(f"Searching customers with query: {q}, limit: {limit}")
    return svc_search_customers(q, limit)


# MCP tool: get_customer
@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int):
    # Get a customer by id
    log_info(f"Fetching customer with ID: {customer_id}")
    customer = svc_get_customer(customer_id)
    if not customer:
        log_error(f"Customer not found: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


# MCP tool: list_orders_for_customer
@router.get("/{customer_id}/orders", response_model=List[OrderRead])
def list_orders_for_customer(customer_id: int, limit: int = 25):
    # List orders for a customer, capped at 25
    log_info(f"Listing orders for customer ID: {customer_id}, limit: {limit}")
    return svc_list_orders_for_customer(customer_id, limit)


@router.get("/", response_model=List[CustomerRead])
def get_customers():
    # Get all customers
    log_info("Fetching all customers.")
    return svc_list_customers()


@router.post("/", response_model=CustomerRead)
def create_customer(customer: CustomerCreate):
    # Create a new customer from validated input
    try:
        result = svc_create_customer(customer)
        log_info(f"Created customer: {result.id}")
        return result
    except Exception as e:
        log_error("Error creating customer", e)
        raise HTTPException(status_code=500, detail="Failed to create customer")


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int):
    # Get a customer by id
    log_info(f"Fetching customer with ID: {customer_id}")
    customer = svc_get_customer(customer_id)
    if not customer:
        log_error(f"Customer not found: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.get("/{customer_id}/orders", response_model=List[OrderRead])
def list_orders(customer_id: int):
    # List orders for a customer
    log_info(f"Listing orders for customer ID: {customer_id}")
    return svc_list_orders_for_customer(customer_id)


@router.post("/orders", response_model=OrderRead)
def create_order(order: OrderCreate):
    try:
        # Create a new order for a customer (requires auth)
        result = svc_create_order(order)
        log_info(f"Created order: {result.id} for customer {result.customer_id}")
        return result
    except ValueError as e:
        log_error("Error creating order", e)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        log_error("Unexpected error creating order", e)
        raise HTTPException(status_code=500, detail="Failed to create order")
