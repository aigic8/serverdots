# serverdots

Server configuration files: [Docker Compose](https://docs.docker.com/compose/) stacks for [Traefik](https://traefik.io/) and [Paseo](https://paseo.sh/), provisioned via [just](https://github.com/casey/just) files.

## Layout

```
compose-files/
├── traefik/          # Traefik v3 reverse proxy entrypoint for all stacks
│   ├── docker-compose.yaml
│   ├── justfile
│   └── config/traefik.yaml   # static configuration
└── paseo/            # Paseo coding-agent web UI, running behind Traefik
    ├── docker-compose.yaml
    ├── justfile
    ├── Dockerfile
    ├── setup.py      # container provisioning script (Arch Linux based)
    └── .gitignore    # ignores the ./v/ bind-mount directory
```

## Stacks

### Traefik

Gateway stack that terminates TLS for every other stack via Cloudflare DNS-01 ACME challenges:

- Built from the `traefik:v3.7` image, mounted with the Docker socket and Docker provider enabled (`exposedByDefault: false`), so backends opt in with traefik labels.
- Uses a Cloudflare certificates resolver.
- Exposes the dashboard on the `websecure` endpoint at the host given by `TRAEFIK_HOST`.
- The dynamic provider watches `/etc/traefik/conf/` inside `./config/`.

### Paseo

Self-hosted [Paseo](https://paseo.sh/) coding-agent container:

- Arch Linux based image, provisioned by `setup.py`: zsh as default shell, dev tools (neovim, ripgrep, chromium, etc.), language runtimes (Go, Rust, uv, Node via fnm, Bun), and the [pi coding agent](https://pi.dev/) plus the stealth Chrome DevTools MCP server (patched to run headless by default).
- The daemon listens on `0.0.0.0:6767` inside the container, published only on localhost and fronted by Traefik TLS on `PASEO_HOST`.
- Runtime state lives in bind-mounts under `./v/` (`v/paseo`, `v/pi`, `v/mcp`, `v/ws`), created by the justfile so they are owned by the user, not Docker.

## Usage

Both stacks join an external Docker network named `frontend` created by the Traefik stack, so start Traefik first, then any backend stack:

```sh
# 1. Traefik
cd compose-files/traefik
export CF_DNS_API_TOKEN=...   # Cloudflare API token used for DNS-01 challenges
export TRAEFIK_HOST=traefik.example.com
just run

# 2. Paseo
cd compose-files/paseo
export PASEO_PASSWORD=...     # Paseo web UI password
export PASEO_HOST=paseo.example.com
just run                      # or: just build-no-cache
```

| Variable | Used by | Purpose |
|---|---|---|
| `CF_DNS_API_TOKEN` | traefik | Cloudflare API token for ACME DNS-01 challenges |
| `TRAEFIK_HOST` | traefik | Hostname serving the Traefik dashboard |
| `TRAEFIK_LOG_LEVEL` | traefik | Log level, `ERROR` by default |
| `PASEO_PASSWORD` | paseo | Paseo web UI password (required) |
| `PASEO_HOST` | paseo | Hostname serving the Paseo UI |

## Notes

Some of the tracked files are stored base64-encoded (the original README was a single base64 line); decode with e.g. `base64 -d < file` to inspect them.
