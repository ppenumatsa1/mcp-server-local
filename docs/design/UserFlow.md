# User Flow - Customer Demo

## Actors

- **Developer/Agent**: interacts with MCP server (tools/resources).
- **Customer API user**: interacts with API endpoints directly (REST).
- **System**: SQLite DB for persistence.

## Flows

### 1. Customer CRUD via API

1. User calls `POST /customers` to create.
2. FastAPI validates + stores in SQLite.
3. User retrieves with `GET /customers/{id}`.

### 2. Orders Flow

1. User creates order via `POST /orders`.
2. Linked to a `customer_id`.
3. Retrieve via `/customers/{id}/orders`.

### 3. MCP Discovery, Tools, Resources & Calls

1. Agent connects to MCP server (`/mcp`).
2. Discovers available tools:
   - `get_customer`: Fetch a customer by ID.
   - `search_customers`: Search customers by name.
   - `list_orders_for_customer`: List orders for a given customer.
3. Discovers resources:
   - `res://customer/fields`: Data dictionary and PII flags for customer fields.
   - `res://customer/rate-limits`: Rate limit and pagination policy.
   - `res://customer/openapi`: Excerpt of the underlying API's OpenAPI spec.
4. Calls a tool → MCP proxies to FastAPI API, using internal HTTP calls and bearer token if configured.
5. Response is mapped to Pydantic schemas and returned to the client.

### 4. Prompts

- `summarize_customer_profile`: Guides agents to call `get_customer` and `list_orders_for_customer`, then produce a concise summary (with masking of PII unless policy allows).
