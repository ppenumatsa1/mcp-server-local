# Project Structure - Customer Demo

## High-Level Layout

```
mcp-server-poc-azure/
├── backend/             # FastAPI + MCP server
│   ├── app/
│   │   ├── core/        # config, auth, utilities
│   │   ├── db/          # SQLite models, migrations
│   │   ├── routes/      # FastAPI routers
│   │   ├── services/    # business logic, DB access
│   │   └── main.py      # entrypoint
│   ├── mcp/             # MCP server (tools, resources, prompts)
│   └── requirements.txt
├── deploy/              # Docker, env, manifests
├── frontend/            # (Optional UI)
├── infra/               # IaC (Terraform/Bicep, Azure)
├── scripts/             # CLI utilities, db init
└── docs/design/         # PRD, TechStack, etc.
```

## Modular Design

- **API Layer (FastAPI)**: clean routes → services → db.
- **DB Layer**: start with SQLite, swappable with Cosmos DB.
- **MCP Layer**: sits alongside API, proxies and exposes standardized tools/resources.
- **Infra**: Containerized, ready for ACA/AKS deployment.
