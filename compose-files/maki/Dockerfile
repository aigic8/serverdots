# Full Oz dev environment image, with maki installed on top.
# https://github.com/warpdotdev/oz-dev-environments
FROM warpdotdev/dev-full:latest

# maki ships a static musl binary for x86_64 and aarch64. The script installs
# to ~/.local/bin.
# https://maki.sh/docs/quick-start/
RUN curl -fsSL https://maki.sh/install.sh | sh

ENV PATH="/root/.local/bin:${PATH}"

# Open Terminal lets Open WebUI drive the agent over HTTP. It spawns
# `maki acp` as a child process, see OPEN_TERMINAL_ACP_AGENTS in
# docker-compose.yaml. Requires Python 3.11+, provided by the base image.
# https://docs.openwebui.com/features/open-terminal/
RUN pip3 install --break-system-packages open-terminal

RUN mkdir /root/ws
WORKDIR /root/ws

# The base image entrypoint stays as is. Language runtimes come preinstalled
# in the full image, no CODEX_ENV_* configuration is needed. Open Terminal
# listens on port 8000 and launches `maki acp` per agent session, with the
# working dir (/root/ws) as the session directory. Open WebUI connects over
# the shared docker network, no ports or docker socket needed.
CMD ["open-terminal", "run", "--host", "0.0.0.0", "--port", "8000"]
