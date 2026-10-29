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

Each service is a separate Compose project connected to the external Docker
network `frontend`.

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
configuration, and workspace under its own `v/` directory. Back up these
directories and Traefik's certificate storage before rebuilding or migrating a
server.

Keep `.env` files, API tokens, passwords, certificate data, and runtime
directories out of commits. Not every service directory has ignore rules, so
check `git status` before staging files.
