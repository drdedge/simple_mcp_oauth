from __future__ import annotations

import logging
from typing import Literal

from fastmcp import FastMCP

logger = logging.getLogger(__name__)

Operation = Literal["add", "subtract", "multiply", "divide"]


def calculate_operation(operation: str, a: float, b: float) -> dict[str, float | str | bool | None]:
    """Perform arithmetic with clear structured responses for tool clients."""
    logger.debug("calculate_operation called operation=%s a=%s b=%s", operation, a, b)

    if operation == "add":
        result = a + b
        message = "Calculation completed successfully."
    elif operation == "subtract":
        result = a - b
        message = "Calculation completed successfully."
    elif operation == "multiply":
        result = a * b
        message = "Calculation completed successfully."
    elif operation == "divide":
        if b == 0:
            response = {
                "ok": False,
                "operation": operation,
                "a": a,
                "b": b,
                "result": None,
                "message": "Division by zero is not allowed.",
            }
            logger.debug("calculate_operation result=%s", response)
            return response

        result = a / b
        message = "Calculation completed successfully."
    else:
        response = {
            "ok": False,
            "operation": operation,
            "a": a,
            "b": b,
            "result": None,
            "message": f"Unsupported operation: {operation}",
        }
        logger.debug("calculate_operation result=%s", response)
        return response

    response = {
        "ok": True,
        "operation": operation,
        "a": a,
        "b": b,
        "result": result,
        "message": message,
    }
    logger.debug("calculate_operation result=%s", response)
    return response


def register(mcp: FastMCP) -> None:
    """Register calculator MCP tools."""
    logger.debug("Registering calculator tools.")

    @mcp.tool(name="calculate", description="Perform add/subtract/multiply/divide on two numbers.")
    async def calculate(operation: Operation, a: float, b: float) -> dict[str, float | str | bool | None]:
        logger.debug("Tool calculate invoked operation=%s a=%s b=%s", operation, a, b)
        response = calculate_operation(operation=operation, a=a, b=b)
        logger.debug("Tool calculate returning response=%s", response)
        return response
