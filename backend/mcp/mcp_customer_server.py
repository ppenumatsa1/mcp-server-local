# backend/mcp/mcp_customer_server.py
"""
HTTP-only MCP server for testing and development.
No authentication, pure HTTP transport.
"""
import os
import json
from typing import Optional, List
import sys
import logging
from pydantic import BaseModel, Field

from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route
import uvicorn
from dotenv import load_dotenv
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from .shared_tools import (
    # Tool functions
    get_customer,
    search_customers,
    list_orders_for_customer,
    # Resource functions
    customer_fields,
    rate_limits,
    openapi_excerpt,
    # Prompt functions
    summarize_customer_profile,
    # Models
    Customer,
    Order,
)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

# Load environment
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(str(env_path))
    print(f"Loaded environment from {env_path}")
else:
    load_dotenv()

print("HTTP MCP server (no auth) starting...")

# -------------------
# MCP Server Setup
# -------------------
mcp = FastMCP("customer-mcp-http")


# Register tools
@mcp.tool()
async def get_customer_tool(customer_id: str) -> Customer:
    """Fetch a customer by ID."""
    return await get_customer(customer_id)


@mcp.tool()
async def search_customers_tool(q: str = None, limit: int = 25) -> list[Customer]:
    """Search customers by name. Caps `limit` at 25."""
    return await search_customers(q, limit)


@mcp.tool()
async def list_orders_for_customer_tool(
    customer_id: str, limit: int = 25
) -> list[Order]:
    """List orders for a given customer. Caps `limit` at 25."""
    return await list_orders_for_customer(customer_id, limit)


# Register resources
@mcp.resource("res://customer/fields")
def customer_fields_resource() -> str:
    """Data dictionary & PII flags."""
    return customer_fields()


@mcp.resource("res://customer/rate-limits")
def rate_limits_resource() -> str:
    """Rate limit & pagination policy."""
    return rate_limits()


@mcp.resource("res://customer/openapi")
async def openapi_excerpt_resource() -> str:
    """Expose the underlying API's OpenAPI (trimmed for demo)."""
    return await openapi_excerpt()


# Register prompt
@mcp.prompt()
def summarize_customer_profile_prompt(customer_id: str) -> str:
    """Generate a customer profile summary prompt."""
    return summarize_customer_profile(customer_id)


# -------------------
# HTTP Routes (No Auth)
# -------------------
async def get_tools(request: Request):
    """Get list of available tools (no authentication)."""
    try:
        tools_raw = await mcp.list_tools()
        print(f"Tools found: {len(tools_raw)}")

        # Convert Tool objects to serializable dictionaries
        tools = []
        for tool in tools_raw:
            tool_dict = {
                "name": tool.name,
                "description": tool.description,
            }
            if hasattr(tool, "inputSchema"):
                tool_dict["inputSchema"] = tool.inputSchema
            tools.append(tool_dict)

        return JSONResponse({"tools": tools})
    except Exception as e:
        print(f"Error listing tools: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)


# -------------------
# ASGI App Setup (No Auth Middleware)
# -------------------
starlette_app = Starlette(
    routes=[
        Route("/mcp/tools", get_tools, methods=["GET", "OPTIONS"]),
        Mount("/", app=mcp.streamable_http_app()),
    ]
)

# Only CORS, no authentication middleware
app = CORSMiddleware(
    starlette_app,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
    expose_headers=["Mcp-Session-Id"],
)

# -------------------
# Server entrypoint
# -------------------
if __name__ == "__main__":
    print("Starting HTTP-only MCP server (no auth)")
    uvicorn.run(
        "mcp.mcp_customer_server:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
    )
