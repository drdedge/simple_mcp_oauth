# Azure OAuth FastMCP Calculator (Minimal)

**Status:** active

Minimal FastMCP server secured with Azure OAuth (Microsoft Entra ID).

## What This Repo Contains

- One protected MCP tool: `calculate`
- One server entrypoint: `python run_server.py`
- One OAuth test client: `python test_client.py`
- One local config file with validation: `services/demo_mcp/config.py`
- One shareable config template: `services/demo_mcp/config.example.py`
- One logging/redaction module: `utils/shared/logging.py`

Non-essential scaffolding (extra prompt/resource/registry wrappers) was intentionally removed.

## Project Layout

```text
.
|-- .gitignore
|-- README.md
|-- requirements.txt
|-- run_server.py
|-- test_client.py
|-- services/
|   `-- demo_mcp/
|       |-- __init__.py
|       |-- config.example.py
|       |-- config.py
|       |-- server.py
|       `-- tools.py
|-- tests/
|   `-- test_calculator_logic.py
`-- utils/
    |-- __init__.py
    `-- shared/
        |-- __init__.py
        `-- logging.py
```

## Install

```bash
python -m pip install -r requirements.txt
```

## Config Setup

1. Copy template values from `services/demo_mcp/config.example.py` into your local `services/demo_mcp/config.py`.
2. Set real Azure values:
   - `client_id`
   - `client_secret`
   - `tenant_id`
   - `identifier_uri`
   - `required_scopes` (for example `['read']`)
3. Keep `base_url + redirect_path` exactly aligned with Azure redirect URI.

## Core OAuth Implementation

Implementation lives in `services/demo_mcp/server.py` and uses `AzureProvider`.

### Flow

1. `create_mcp()` configures logging and validates config.
2. `build_azure_auth_provider()` constructs `AzureProvider` with:
   - tenant, client id/secret
   - identifier URI
   - required scopes
   - callback base URL and path
3. FastMCP server starts on HTTP transport (`/mcp` path).
4. `test_client.py` connects with `Client(..., auth='oauth')`.
5. First connection triggers browser OAuth login and callback handling.
6. After token exchange, client calls protected `calculate` tool.

### Required Azure App Settings

- Redirect URI (local): `http://localhost:8000/auth/callback`
- Expose an API scope (example: `read`)
- Access token version v2 (`requestedAccessTokenVersion = 2`)

## Logging Implementation

Logging code is centralized in `utils/shared/logging.py`.

### Behavior

- Console format: timestamp, level, logger, message
- Secret redaction is recursive for dict/list payloads
- Sensitive keys redacted: `client_secret`, `token`, `authorization`, etc.
- JWT-like strings are redacted automatically

### Noise Control

The logger intentionally reduces noisy internals:

- `fakeredis` -> `WARNING`
- `docket` -> `WARNING`
- `mcp.server.tasks` -> `WARNING`
- `httpx/httpcore/urllib3` -> `INFO`

Note: FastMCP internally initializes Docket/task infrastructure. `fakeredis` log lines you saw are from that runtime backend, not from your calculator tool.

## Run Locally

Terminal 1:

```bash
python run_server.py
```

Terminal 2:

```bash
python test_client.py
```

Expected:

- Browser opens Microsoft sign-in
- Consent/login completes
- Client prints JSON calculator outputs

## Remote HTTPS (EC2)

For production/remote use:

1. Set `base_url` in `services/demo_mcp/config.py` to your HTTPS public domain.
2. Set `host = '0.0.0.0'`.
3. Keep `redirect_path` the same (default `/auth/callback`).
4. Add Azure redirect URI with exact HTTPS callback.
5. Put TLS at reverse proxy/load balancer (Nginx/Caddy/ALB).

The app itself serves HTTP; HTTPS is typically terminated at your edge proxy.

## Tests

```bash
python -m unittest discover -s tests -v
```
