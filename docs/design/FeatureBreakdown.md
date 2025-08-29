# Feature Breakdown - Customer Demo

## v1 (MVP)

- [x] FastAPI backend (Customer + Orders endpoints)
- [x] SQLite persistence
- [x] MCP server exposing:
  - Tools: get_customer, search_customers, list_orders_for_customer
  - Resources: data dictionary, error codes, OpenAPI excerpt
  - Prompt: summarize_customer_profile
- [x] JWT auth (API + MCP transport)

## v1.1 (Enhancements)

- [ ] Replace SQLite with Cosmos DB (via SQLAlchemy adapter)
- [ ] Add pagination, sorting
- [ ] Add observability (logging, metrics)

## v2 (Enterprise-ready)

- [ ] Deploy to Azure Container Apps
- [ ] Secure with Azure AD (OAuth2/JWT validation)
- [ ] Register in internal MCP catalog
- [ ] Add CI/CD (GitHub Actions + tests)
