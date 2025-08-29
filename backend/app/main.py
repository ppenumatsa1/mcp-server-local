import os
from dotenv import load_dotenv
from pathlib import Path
from fastapi import FastAPI

# Explicitly load .env from backend/ before anything else
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from .routes import customers_orders_router, health
from .db import models
from .core.logging import log_info, log_error

app = FastAPI(title="customer-demo backend v1")

app.include_router(health.router)
app.include_router(customers_orders_router.router, prefix="/customers")

# MCP router removed for standalone API testing


@app.on_event("startup")
def on_startup():
    try:
        models.create_db_and_tables()
        log_info("Database tables created and seeded.")
    except Exception as e:
        log_error("Failed to initialize database", e)


@app.get("/")
def root():
    log_info("Root endpoint accessed.")
    return {"message": "customer-demo backend v1 running"}
