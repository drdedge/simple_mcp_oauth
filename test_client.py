from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from fastmcp import Client

from services.demo_mcp.config import APP_CONFIG, validate_config
from utils.shared.logging import configure_logging, log_redacted

logger = logging.getLogger(__name__)


def _normalize_tool_result(result: Any) -> dict[str, Any]:
    """Extract the most useful payload from FastMCP CallToolResult."""
    data = getattr(result, "data", None)
    if isinstance(data, dict):
        return data

    structured_content = getattr(result, "structured_content", None)
    if isinstance(structured_content, dict):
        return structured_content

    if data is not None:
        return {"ok": True, "result": data, "message": "Received non-dict data payload."}

    content_blocks: list[str] = []
    for block in getattr(result, "content", []) or []:
        text = getattr(block, "text", None)
        if isinstance(text, str):
            content_blocks.append(text)
        else:
            content_blocks.append(str(block))

    return {
        "ok": not bool(getattr(result, "is_error", False)),
        "result": None,
        "message": "Parsed fallback content blocks.",
        "content": content_blocks,
    }


async def main() -> None:
    configure_logging(APP_CONFIG.server.log_level)
    validate_config(APP_CONFIG)

    server_url = f"{APP_CONFIG.server.base_url.rstrip('/')}{APP_CONFIG.server.mcp_path}"
    logger.info("Connecting to MCP server at %s", server_url)

    async with Client(server_url, auth="oauth") as client:
        logger.info("OAuth authentication completed successfully.")

        test_calls = [
            {"operation": "add", "a": 7, "b": 5},
            {"operation": "divide", "a": 10, "b": 0},
        ]

        for call_args in test_calls:
            log_redacted(logger, logging.DEBUG, "Calling tool calculate with args=", call_args)
            result = await client.call_tool("calculate", arguments=call_args)
            payload = _normalize_tool_result(result)
            log_redacted(logger, logging.DEBUG, "Tool calculate returned payload=", payload)

            print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception:
        logger.exception("OAuth client test failed.")
        raise
