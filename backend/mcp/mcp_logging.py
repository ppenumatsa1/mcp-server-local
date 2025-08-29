import logging
import sys

# Centralized logging setup for MCP modules


def setup_mcp_logging():
    """
    Configure logging for MCP modules.
    - INFO level by default
    - Logs to stderr (for stdio server)
    - Customizable for other handlers if needed
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stderr)],
    )
    return logging.getLogger("mcp")


# Usage:
# from .mcp_logging import setup_mcp_logging
# logger = setup_mcp_logging()
# logger.info("message")
