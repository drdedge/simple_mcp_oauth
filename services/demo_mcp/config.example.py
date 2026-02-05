"""Template configuration for the demo MCP server.

Copy this file to `services/demo_mcp/config.py` and replace placeholders.
Do not commit the real `config.py` file with secrets.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class AzureOAuthConfig:
    client_id: str
    client_secret: str
    tenant_id: str
    identifier_uri: str
    required_scopes: list[str] = field(default_factory=lambda: ["read"])
    additional_authorize_scopes: list[str] = field(default_factory=list)
    base_authority: str = "login.microsoftonline.com"


@dataclass(frozen=True)
class ServerConfig:
    name: str = "Azure OAuth Demo Calculator"
    base_url: str = "http://localhost:8000"
    host: str = "127.0.0.1"
    port: int = 8000
    redirect_path: str = "/auth/callback"
    mcp_path: str = "/mcp"
    log_level: str = "INFO"
    debug: bool = False


@dataclass(frozen=True)
class AppConfig:
    azure: AzureOAuthConfig
    server: ServerConfig


APP_CONFIG = AppConfig(
    azure=AzureOAuthConfig(
        client_id="00000000-0000-0000-0000-000000000000",
        client_secret="REPLACE_WITH_YOUR_CLIENT_SECRET",
        tenant_id="00000000-0000-0000-0000-000000000000",
        identifier_uri="api://00000000-0000-0000-0000-000000000000",
        required_scopes=["read"],
        additional_authorize_scopes=[],
        base_authority="login.microsoftonline.com",
    ),
    server=ServerConfig(),
)
