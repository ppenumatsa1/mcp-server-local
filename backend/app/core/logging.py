import logging
import os
from datetime import datetime

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)

# Setup basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(f"logs/app_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("app_core")


def log_info(message: str) -> None:
    """Log info message"""
    logger.info(message)


def log_error(message: str, error: Exception = None) -> None:
    """Log error message"""
    if error:
        logger.error(f"{message}: {error}")
    else:
        logger.error(message)
