# Tech Stack - Customer Demo

## Backend
- **FastAPI** → REST API framework
- **SQLite** → initial DB (swap to Cosmos DB later)
- **SQLAlchemy** → ORM for DB abstraction
- **MCP Python SDK** → build MCP server with tools/resources/prompts
- **httpx** → proxy from MCP → FastAPI API
- **JWT (PyJWT)** → auth for MCP transport + API

## Frontend
- Simple React/Next.js (optional demo UI)
- TailwindCSS (if UI is included)

## Infrastructure
- **Docker** → containerize app
- **uvicorn** → ASGI server
- **Azure Cosmos DB (optional future)** → scalable DB
- **Azure Container Apps / AKS** → hosting
- **Azure API Management (future)** → gateway

## Dev Tooling
- **Copilot + MCP Inspector** → local agent testing
- **pytest** → testing
- **pre-commit hooks** → linting/formatting
