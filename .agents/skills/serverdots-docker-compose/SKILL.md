---
name: serverdots-docker-compose
description: a specific skill for this project docker compose files
---

When creating a docker compose files note the following items:

- always pass `container_name` to services
- always mention the restart policy in the docker compose files
- for volumes, always mention wether they are read-only, or read and write in
  the compose files
- never hard-code sensitive items in the docker compose files. For the items
  loading from external environment, make sure to use mandatory syntax for
  loading them, or a good default value if it exists. For items which are not
  mandatory and do not have a good default value, just load them normally.
- Always create `example.env` so that environment variables of the compose files
  and their format is visible in there.
- the current project uses traefik running in `frontend` network and cert
  resolver `cloudflare`. However, the network is manually created so it is
  external. We only need https entrypoint for each service, as treafik is
  configured to automatically redirect http to https. In addition, traefik
  should be manually enabled per docker compose files. An example of usage would
  be:
  ```yaml
  services:
    my-service:
      networks:
        - frontend
      labels:
        - 'traefik.enable=true'
        - 'traefik.http.routers.paseo-https.tls=true'
        - 'traefik.http.routers.paseo-https.tls.certresolver=cloudflare'
        - 'traefik.http.routers.paseo-https.rule=Host(`${PASEO_HOST:? PASEO_HOST
          env variable is required}`)'
        - 'traefik.http.routers.paseo-https.entrypoints=websecure'
        - 'traefik.http.routers.paseo-https.service=paseo-srv'
        - 'traefik.http.services.paseo-srv.loadbalancer.server.port=6767'
  networks:
    frontend:
      external: true
  ```
- make sure container logs are on the container's stdout, in structured json
  format, (link the log file to stdout if that is not the case), and containers
  have `logs=true` label so their logs would be collected by central log
  collection using vector
