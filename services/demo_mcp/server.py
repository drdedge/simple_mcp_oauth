from __future__ import annotations

import logging
from dataclasses import asdict

from fastmcp import FastMCP
from fastmcp.server.auth.providers.azure import AzureProvider

from services.demo_mcp.config import APP_CONFIG, validate_config
from services.demo_mcp.tools import register as register_tools
from utils.shared.logging import configure_logging
from utils.shared.logging import log_redacted

logger = logging.getLogger(__name__)


def build_azure_auth_provider() -> AzureProvider:
    """Create the Azure OAuth provider from static app config.

    Notes:
    - `tenant_id` and `required_scopes` are required by FastMCP AzureProvider.
    - `base_url` and `redirect_path` must match Azure App Registration callback URI.
    - Secrets are logged through redaction helpers only.
    """
    kwargs = {
        "client_id": APP_CONFIG.azure.client_id,
        "client_secret": APP_CONFIG.azure.client_secret,
        "tenant_id": APP_CONFIG.azure.tenant_id,
        "identifier_uri": APP_CONFIG.azure.identifier_uri,
        "base_url": APP_CONFIG.server.base_url,
        "redirect_path": APP_CONFIG.server.redirect_path,
        "required_scopes": APP_CONFIG.azure.required_scopes,
        "additional_authorize_scopes": APP_CONFIG.azure.additional_authorize_scopes,
        "base_authority": APP_CONFIG.azure.base_authority,
    }
    log_redacted(logger, logging.DEBUG, "Initializing AzureProvider with config=", kwargs)
    provider = AzureProvider(**kwargs)
    logger.info(
        "AzureProvider ready tenant_id=%s redirect_path=%s required_scopes=%s",
        APP_CONFIG.azure.tenant_id,
        APP_CONFIG.server.redirect_path,
        APP_CONFIG.azure.required_scopes,
    )
    return provider


def create_mcp() -> FastMCP:
    """Build and configure the FastMCP server instance.

    Core sequence:
    1. Configure structured logging.
    2. Validate local config values.
    3. Build Azure OAuth provider.
    4. Register calculator tool.
    """
    configure_logging(APP_CONFIG.server.log_level)
    validate_config(APP_CONFIG)

    log_redacted(logger, logging.DEBUG, "Loaded application config=", asdict(APP_CONFIG))

    auth_provider = build_azure_auth_provider()

    mcp = FastMCP(
        name=APP_CONFIG.server.name,
        auth=auth_provider,
        tasks=False,
    )

    register_tools(mcp)
    logger.info("FastMCP server initialized name=%s", APP_CONFIG.server.name)

    return mcp


def run() -> None:
    """Start FastMCP over HTTP transport.

    This endpoint is HTTP locally. In remote deployments, terminate TLS at a reverse
    proxy and set `base_url` to an `https://` URL so OAuth callbacks are secure.
    """
    mcp = create_mcp()

    endpoint = f"{APP_CONFIG.server.base_url.rstrip('/')}{APP_CONFIG.server.mcp_path}"
    logger.info(
        "Starting Azure OAuth FastMCP server endpoint=%s host=%s port=%s",
        endpoint,
        APP_CONFIG.server.host,
        APP_CONFIG.server.port,
    )

    mcp.run(
        transport="http",
        host=APP_CONFIG.server.host,
        port=APP_CONFIG.server.port,
        path=APP_CONFIG.server.mcp_path,
        log_level=APP_CONFIG.server.log_level,
        show_banner=True,
    )
