from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from typing import Any

REDACTION_MASK = "***REDACTED***"

SENSITIVE_KEYS = {
    "access_token",
    "authorization",
    "client_secret",
    "password",
    "refresh_token",
    "secret",
    "token",
}

SENSITIVE_SUBSTRINGS = ("token", "secret", "authorization", "password")

_LOGGING_CONFIGURED = False


def _is_sensitive_key(key: str) -> bool:
    normalized = key.lower()
    return normalized in SENSITIVE_KEYS or any(fragment in normalized for fragment in SENSITIVE_SUBSTRINGS)


def _looks_sensitive_text(value: str) -> bool:
    candidate = value.strip().lower()
    if candidate.startswith("bearer "):
        return True
    return value.count(".") >= 2 and len(value) > 40


def redact_data(value: Any, parent_key: str | None = None) -> Any:
    """Recursively redact secrets from mappings and sequences."""
    if parent_key and _is_sensitive_key(parent_key):
        return REDACTION_MASK

    if isinstance(value, Mapping):
        return {str(key): redact_data(inner_value, parent_key=str(key)) for key, inner_value in value.items()}

    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [redact_data(item) for item in value]

    if isinstance(value, str) and _looks_sensitive_text(value):
        return REDACTION_MASK

    return value


def configure_logging(level: str = "DEBUG") -> None:
    """Configure console logging for server and client.

    Logging policy:
    - App logs use timestamp + level + logger name.
    - Sensitive values are redacted before logging.
    - Noisy framework internals are reduced by default.
    """
    global _LOGGING_CONFIGURED

    if _LOGGING_CONFIGURED:
        logging.getLogger().setLevel(getattr(logging, level.upper(), logging.DEBUG))
        return

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.DEBUG),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )

    # Keep lower-value dependency logs less noisy by default.
    logging.getLogger("httpx").setLevel(logging.INFO)
    logging.getLogger("httpcore").setLevel(logging.INFO)
    logging.getLogger("urllib3").setLevel(logging.INFO)
    logging.getLogger("fakeredis").setLevel(logging.WARNING)
    logging.getLogger("docket").setLevel(logging.WARNING)
    logging.getLogger("mcp.server.tasks").setLevel(logging.WARNING)

    _LOGGING_CONFIGURED = True


def log_redacted(logger: logging.Logger, level: int, message: str, payload: Any | None = None) -> None:
    """Log structured payloads after applying recursive secret redaction."""
    if payload is None:
        logger.log(level, message)
        return

    logger.log(level, "%s %s", message, redact_data(payload))
