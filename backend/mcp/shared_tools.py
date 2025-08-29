# backend/mcp/shared_tools.py
"""
Shared MCP tools and resources that can be used by both stdio and HTTP transports.
"""
import os
import json
from typing import Optional, List
import httpx
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from pathlib import Path
from .mcp_logging import setup_mcp_logging

# Load environment configuration
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(str(env_path))
else:
    load_dotenv()

# Configuration
API_BASE = os.getenv("API_BASE", "http://localhost:8000")
logger = setup_mcp_logging()
logger.info(f"Using API_BASE: {API_BASE}")


# -------------------
# Models
# -------------------
class Customer(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    dob: Optional[str] = None  # Date of birth
    is_active: Optional[bool] = True


class Order(BaseModel):
    id: int
    customer_id: int
    item: str
    amount: float
    status: Optional[str] = None
    created_at: Optional[str] = None


# -------------------
# MCP Tool Functions
# -------------------
async def get_customer(customer_id: int) -> Customer:
    """Fetch a customer by ID."""
    # no downstream API token required for local MCP server
    headers = {}
    url = f"{API_BASE}/customers/{customer_id}"
    logger.debug(f"Making request to {url}")
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, headers=headers, timeout=10)
            logger.debug(f"Response status: {r.status_code}")
            r.raise_for_status()
            return Customer(**r.json())
    except Exception as e:
        logger.error(f"Error in get_customer: {e}")
        raise


async def search_customers(
    q: Optional[str] = None,
    limit: int = Field(default=25, le=25, ge=1),
) -> List[Customer]:
    """Search customers by name. Caps `limit` at 25."""
    # no downstream API token required for local MCP server
    headers = {}
    url = f"{API_BASE}/customers/search"
    logger.debug(f"Making request to {url} with q={q}, limit={limit}")
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                url,
                params={"q": q, "limit": limit},
                headers=headers,
                timeout=10,
            )
            logger.debug(f"Response status: {r.status_code}")
            r.raise_for_status()
            return [Customer(**c) for c in r.json()]
    except Exception as e:
        logger.error(f"Error in search_customers: {e}")
        raise


async def list_orders_for_customer(
    customer_id: int,
    limit: int = Field(default=25, le=25, ge=1),
) -> List[Order]:
    """List orders for a given customer. Caps `limit` at 25."""
    # no downstream API token required for local MCP server
    headers = {}
    url = f"{API_BASE}/customers/{customer_id}/orders"
    logger.debug(f"Making request to {url} with limit={limit}")
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                url,
                params={"limit": limit},
                headers=headers,
                timeout=10,
            )
            logger.debug(f"Response status: {r.status_code}")
            r.raise_for_status()
            return [Order(**o) for o in r.json()]
    except Exception as e:
        logger.error(f"Error in list_orders_for_customer: {e}")
        raise


# -------------------
# MCP Resource Functions
# -------------------
def customer_fields() -> str:
    """Data dictionary & PII flags."""
    return (
        "Customer fields:\n"
        "- id (string, unique)\n"
        "- name (string)\n"
        "- email (string, PII)\n"
        "- phone (string, PII, optional)\n"
        "- address (string, optional)\n"
        "- dob (string, optional, PII)\n"
        "- is_active (bool, optional)\n"
    )


def rate_limits() -> str:
    """Rate limit & pagination policy."""
    return (
        "Default limit: 25 items\n"
        "Max limit: 25 items\n"
        "Timeout: 10s per tool call\n"
    )


async def openapi_excerpt() -> str:
    """Expose the underlying API's OpenAPI (trimmed for demo)."""
    # no downstream API token required for local MCP server
    headers = {}
    url = f"{API_BASE}/openapi.json"
    logger.debug(f"Making request to {url}")
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, headers=headers, timeout=10)
            logger.debug(f"Response status: {r.status_code}")
            r.raise_for_status()
            spec = r.json()
        subset = {
            "info": spec.get("info", {}),
            "paths": {
                k: v
                for k, v in spec.get("paths", {}).items()
                if k.startswith("/customers")
            },
        }
        return json.dumps(subset, indent=2)
    except Exception as e:
        logger.error(f"Error in openapi_excerpt: {e}")
        raise


# -------------------
# MCP Prompt Functions
# -------------------
def summarize_customer_profile(customer_id: int) -> str:
    """
    Guide:
    1) Call get_customer(customer_id)
    2) Call list_orders_for_customer(customer_id)
    3) Produce a short profile; mask email/phone/dob unless policy allows.
    """
    return (
        "You will summarize a customer profile.\n"
        f"- customer_id: {customer_id}\n"
        "Call the tools in order and then write a concise summary."
    )
