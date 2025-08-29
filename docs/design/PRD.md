# Product Requirements Document (PRD) - Customer Demo

## Overview
A demo application to showcase:
- A simple **Customer API** (FastAPI + SQLite).
- An **MCP Server** layer to expose the API as discoverable tools/resources/prompts.
- A modular design so it can grow into enterprise-grade (Cosmos DB, auth, observability, etc).

## Goals
- Provide a working reference for building MCP servers on top of APIs.
- Enable clients (agents, chatbots) to discover tools/resources without custom integrations.
- Keep backend modular for easy extension (DB swap, services, auth providers).

## Non-Goals
- Full production-grade SaaS.
- Complex frontends (demo UI only).

## Success Criteria
- CRUD operations for customers/orders work with SQLite.
- MCP server exposes tools/resources/prompts for Customer API.
- Agents can discover and call these tools.

## Assumptions
- Local dev with SQLite → can later switch to Cosmos DB (same service abstraction).
- Deployment via container (Docker).
- Internal-only (not exposed publicly).
