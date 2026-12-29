# serverdots

**NOTE:** Readme is AI generated.

Personal server configuration for self-hosted services managed with Docker
Compose.

## Services

| Directory                | Service  | Purpose                                                         |
| ------------------------ | -------- | --------------------------------------------------------------- |
| `compose-files/traefik`  | Traefik  | HTTPS reverse proxy with Cloudflare DNS-based certificates      |
| `compose-files/opencode` | OpenCode | Coding agent server with persistent configuration and workspace |
| `compose-files/paseo`    | Paseo    | Custom container with Paseo, Pi, and development tools          |
| `compose-files/maki`     | Maki     | ACP coding agent container based on codex-universal               |
| `compose-files/openwebui` | Open WebUI | Self-hosted chat interface for LLM providers                    |
| `compose-files/dufs`     | Dufs     | File server with web UI, WebDAV, and upload support             |

Each service is a separate Compose project. The services exposing a web
interface connect to the external Docker network `frontend`. Maki runs as a
background ACP container and joins no network.

## Requirements

- Docker Engine and the Docker Compose plugin
- [just](https://just.systems/) to run the supplied recipes
- Public hostnames pointing to your server and a Cloudflare-managed DNS zone
- A Cloudflare API token with DNS permissions for certificate issuance
- Ports 80 and 443 available for Traefik

## Getting started

Run commands from the repository root unless a service directory is shown.

### Create the shared network

Create this once before starting the services.

```sh
docker network create frontend
```

### Start Traefik

Set the public dashboard hostname and Cloudflare token in your shell, then start
the proxy.

```sh
cd compose-files/traefik
export TRAEFIK_HOST=traefik.example.com
export CF_DNS_API_TOKEN=replace-with-your-cloudflare-token
just run
```

Review `compose-files/traefik/config/traefik.yaml` and change the ACME contact
email before deploying. Certificates are persisted in
`compose-files/traefik/data/certs/`.

The dashboard router has no authentication middleware configured. Add
authentication or restrict access before exposing it publicly. Traefik also
mounts the Docker socket, which grants sensitive access to the Docker host.

### Start OpenCode

In a separate shell, configure the supplied environment template.

```sh
cd compose-files/opencode
cp example.env .env
# Edit .env with your hostname and a strong server password.
just run
```

`OPENCODE_HOST` and `OPENCODE_SERVER_PASSWORD` are required. The HTTP Basic
authentication username defaults to `opencode`. Provider API keys are optional
and can also be configured through `/connect`.

Traefik serves the configured hostname over HTTPS. The direct server port is
bound only to localhost on port 4096.

### Start Paseo

In a separate shell, set the hostname and password before starting the custom
container.

```sh
cd compose-files/paseo
export PASEO_HOST=paseo.example.com
export PASEO_PASSWORD=replace-with-a-strong-random-password
just run
```

Compose builds the local Dockerfile when an image is needed. Use
`just build-no-cache` in this directory to force a fresh build. The direct
service port is bound only to localhost on port 6767.

### Start Maki

Maki runs as a background container in ACP mode, driven from an ACP-capable
editor such as Zed over stdio.

```sh
cd compose-files/maki
cp example.env .env
# Edit .env to set provider API keys, or log in inside the container instead.
just run
```

`just run` starts the container in the background. The first start configures
the language runtimes selected through the `CODEX_ENV_*` variables. Provider
access can be configured by exporting an API key from `example.env` or by
running `maki auth login` inside the container, which persists in the state
volume.

```sh
docker exec -it maki bash
```

Add Maki to the editor as a custom agent server. For Zed, use this entry in
`settings.json`.

```json
"agent_servers": {
  "Maki": {
    "type": "custom",
    "command": "docker",
    "args": ["exec", "-i", "-w", "/root/ws", "maki", "maki", "acp"],
    "env": {}
  }
}
```

Sessions and their working directories live inside the container, so put
projects under `v/ws` or mount more directories in the compose file. ACP never
asks for folder trust, so run `maki trust add` on each project inside the
container, match it with a `trust.paths` pattern in `init.lua`, or append
`--trust` to the args. A model can be pinned the same way, for example
`["acp", "-m", "anthropic/claude-sonnet-4-6"]`.

This container exposes no ports and is not attached to the `frontend` network.

### Start Open WebUI

In a separate shell, configure the supplied environment template.

```sh
cd compose-files/openwebui
cp example.env .env
# Edit .env with your hostname and the output of `openssl rand -hex 32`.
just run
```

`OPENWEBUI_HOST` and `WEBUI_SECRET_KEY` are required. The secret key signs
sessions, so a fixed value keeps users logged in when the container is
recreated. Open WebUI publishes an official image, so no local build is
needed. Traefik serves the configured hostname over HTTPS. The direct service
port is bound only to localhost on port 3000.

### Start Dufs

In a separate shell, configure the supplied environment template.

```sh
cd compose-files/dufs
cp example.env .env
# Edit .env with your hostname and a strong password.
just run
```

`DUFS_HOST` and `DUFS_PASSWORD` are required. The username defaults to `admin`,
and `DUFS_ALLOW_ALL` defaults to `true`, enabling upload, delete, search, and
archive operations. Dufs publishes an official image, so no local build is
needed. Traefik serves the configured hostname over HTTPS, and the container
exposes no host port.

## Operation and persistent data

The `just run` recipes create local data directories and run `docker compose up`
in the foreground. To run in the background, create those directories with the
recipe first, stop the foreground process, and run `docker compose up -d` from
the same service directory.

Useful commands from any service directory follow.

```sh
docker compose ps
docker compose logs -f
docker compose down
```

OpenCode persists its data, configuration, and workspace under its `v/`
directory. Paseo persists its settings, Pi agent configuration, MCP
configuration, and workspace under its own `v/` directory. Maki persists its
configuration (`v/config`, holding `init.lua`, `permissions.toml`, `mcp.toml`,
`providers.toml`, `commands/`, `skills/`, and `themes/`), data (`v/share`),
sessions and auth tokens (`v/state`), and logs (`v/logs`) under its `v/`
directory. Open WebUI persists chats, users, settings, and uploads in
`v/data`, mounted at `/app/backend/data` inside the container. Dufs stores its
served files in `v/data`, mounted at `/data` inside the container. Back up
these directories and Traefik's certificate storage before rebuilding or
migrating a server.

Keep `.env` files, API tokens, passwords, certificate data, and runtime
directories out of commits. Not every service directory has ignore rules, so
check `git status` before staging files.
