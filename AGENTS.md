# AGENTS.md

This file is a practical runbook for engineers/agents working on this repo.
It focuses on Azure OAuth integration details, especially redirect URI behavior.

## Purpose

This project exposes a FastMCP server secured by Azure (Microsoft Entra ID) OAuth.
The server uses FastMCP's Azure OAuth provider and runs as a protected MCP endpoint.

Core entry points:

- Server: `run_server.py`
- Client test: `test_client.py`
- Local config (not committed): `services/demo_mcp/config.py`
- Config template (committed): `services/demo_mcp/config.example.py`

## Architecture (OAuth)

High-level components:

1. FastMCP server (`services/demo_mcp/server.py`)
2. Azure OAuth provider (`AzureProvider`)
3. Azure App Registration (tenant/client/secret/scopes)
4. MCP client (`test_client.py`) using `auth="oauth"`

Relevant server route behavior:

- Protected MCP endpoint: `/{mcp_path}` (default `/mcp`)
- OAuth callback endpoint: `{base_url}{redirect_path}` (default `http://localhost:8000/auth/callback`)
- OAuth metadata endpoints (served by FastMCP OAuth proxy):
  - `/.well-known/oauth-authorization-server`
  - `/.well-known/oauth-protected-resource/{mcp_path}`

## Redirect URI Model (Critical)

There are **two different redirect URIs** in this flow.

### A) Azure App Redirect URI (server-side callback)

Configured in Azure App Registration and must match:

- `base_url + redirect_path`

Example local:

- `base_url = "http://localhost:8000"`
- `redirect_path = "/auth/callback"`
- Azure redirect URI = `http://localhost:8000/auth/callback`

Example remote:

- `base_url = "https://mcp.example.com"`
- `redirect_path = "/auth/callback"`
- Azure redirect URI = `https://mcp.example.com/auth/callback`

### B) Client Local Redirect URI (ephemeral callback)

During auth, the MCP client creates a temporary localhost callback like:

- `http://localhost:<random_port>/callback`

This is used between:

1. MCP client and FastMCP OAuth proxy authorize flow
2. FastMCP OAuth proxy and MCP client code handoff

It is **not** the same as the Azure App Registration redirect URI.

## End-to-End OAuth Flow

1. Client calls MCP endpoint (`/mcp`) and gets `401` (expected before auth).
2. Client reads OAuth metadata from server well-known endpoints.
3. Client dynamically registers with server OAuth proxy (`/register`).
4. Client opens browser against server authorize endpoint (`/authorize`).
5. Server redirects user to Azure authorize URL.
6. Azure authenticates user and redirects to server callback (`base_url + redirect_path`).
7. Server processes Azure callback, then redirects back to client local callback (`localhost:<random>/callback`).
8. Client exchanges code for token and retries MCP call with auth.

## Azure App Registration Setup (Required)

In Azure Portal:

1. Create App Registration.
2. Set supported account type (usually single tenant unless you need multi-tenant).
3. Add redirect URI:
   - Local: `http://localhost:8000/auth/callback`
   - Remote: your HTTPS callback URI
4. Expose an API:
   - Set Application ID URI (for example `api://<client_id>`)
   - Create at least one scope (for example `read`)
5. Manifest:
   - Set `requestedAccessTokenVersion` to `2`
6. Create client secret and copy secret value.

Required values to place into local `services/demo_mcp/config.py`:

- `client_id`
- `client_secret`
- `tenant_id` (UUID, or `organizations` / `consumers`)
- `identifier_uri` (must match Azure Application ID URI)
- `required_scopes` (unprefixed names like `["read"]`)

## Local Setup and Run

1. Install dependencies:
   - `python -m pip install -r requirements.txt`
2. Copy/update local config:
   - Create/edit `services/demo_mcp/config.py` from template
3. Run server:
   - `python run_server.py`
4. Run client in second terminal:
   - `python test_client.py`
5. Complete browser login/consent.

## Remote Setup (EC2 / VM / Container Host)

Use HTTPS externally and terminate TLS at edge (Nginx/Caddy/ALB).

Config adjustments:

- `base_url = "https://<public-domain>"`
- `host = "0.0.0.0"`
- `port` to internal app port
- keep `redirect_path` aligned with Azure redirect URI

Azure adjustments:

- Add redirect URI matching remote callback exactly:
  - `https://<public-domain>/auth/callback`

Network requirements:

- Public HTTPS to reverse proxy
- Reverse proxy forwards to app host/port
- Callback path routed to app

## Logging and Redaction

Centralized in `utils/shared/logging.py`.

Features:

- Structured console format with timestamp, level, logger name
- Recursive payload redaction (`client_secret`, `token`, `authorization`, etc.)
- JWT-like token string masking
- Dependency noise suppression:
  - `fakeredis`, `docket`, `mcp.server.tasks` set to warning

Notes:

- FastMCP initializes task infrastructure internally; this can generate runtime logs.
- These logs are not calculator tool logic and can be reduced with logger levels.

## Common Redirect/Scope Failures

### `AADSTS50011` (redirect URI mismatch)

Cause:

- Azure redirect URI does not exactly equal `base_url + redirect_path`.

Fix:

- Update both Azure app registration and local config so they match exactly.

### `AADSTS900021` (invalid tenant)

Cause:

- Placeholder or invalid `tenant_id`.

Fix:

- Use real tenant UUID or valid alias (`organizations`/`consumers`).

### `invalid_scope`

Cause:

- Scope missing in Azure Expose an API, or mismatched config.

Fix:

- Create scope in Azure and set `required_scopes` to unprefixed name.

## Security and Secrets

Rules for this repo:

- Never commit `services/demo_mcp/config.py` (ignored in `.gitignore`).
- Commit only `services/demo_mcp/config.example.py`.
- Rotate secrets immediately if exposed.
- Use short-lived secrets and managed secret stores in production.

## Quick Verification Checklist

1. `config.py` has real tenant/client/secret and identifier URI.
2. Azure redirect URI equals `base_url + redirect_path`.
3. Expose an API scope exists and matches `required_scopes`.
4. Server starts without validation errors.
5. Client OAuth login completes and tool call returns JSON.

