# backend/mcp/mcp_stdio_server.py
"""
Pure MCP stdio server for Claude integration.
No HTTP dependencies, no authentication middleware.
Clean, minimal MCP-only implementation.
"""
import sys
from .mcp_logging import setup_mcp_logging
import traceback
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

logger = setup_mcp_logging()


# Global exception handler to print uncaught exceptions to stderr
def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    logger.error("Uncaught exception:")
    traceback.print_exception(exc_type, exc_value, exc_traceback, file=sys.stderr)


sys.excepthook = handle_exception

logger.info("MCP stdio server starting...")

# -------------------
# MCP Server Setup
# -------------------
mcp = FastMCP("customer-mcp")


# Register tools
@mcp.tool()
async def get_customer_tool(customer_id: int) -> Customer:
    """Fetch a customer by ID."""
    return await get_customer(customer_id)


@mcp.tool()
async def search_customers_tool(q: str = None, limit: int = 25) -> list[Customer]:
    """Search customers by name. Caps `limit` at 25."""
    return await search_customers(q, limit)


@mcp.tool()
async def list_orders_for_customer_tool(
    customer_id: int, limit: int = 25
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
def summarize_customer_profile_prompt(customer_id: int) -> str:
    """Generate a customer profile summary prompt."""
    return summarize_customer_profile(customer_id)


def main():
    """Main entry point for stdio MCP server."""
    logger.info("Starting MCP stdio server...")
    logger.info("Environment loaded, tools registered")

    try:
        logger.info("About to call mcp.run()")
        mcp.run()
        logger.info("MCP server stopped normally")
    except Exception as e:
        logger.error(f"Exception in MCP server: {e}")
        traceback.print_exc(file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
