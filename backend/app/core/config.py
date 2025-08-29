from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path


class Settings(BaseSettings):
    # Allow extra environment variables in the .env file so unrelated keys
    # (e.g. MCP_JWT_SECRET) don't cause validation failures.
    model_config = {"extra": "ignore"}
    # Read values from ../.env (or the environment). These are required for
    # predictable runtime behavior in production and tests.
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ALGORITHM: str = Field(..., env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(..., env="ACCESS_TOKEN_EXPIRE_MINUTES")
    AUDIENCE: str = Field(..., env="AUDIENCE")

    # Resolve backend/.env to an absolute path so loading works regardless
    # of the current working directory used to start the process.
    model_config.update(
        {
            "extra": "ignore",
            "env_file": str(Path(__file__).resolve().parents[2] / ".env"),
        }
    )


settings = Settings()
