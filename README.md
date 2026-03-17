# URL Shortener Microservices

Small microservices example providing an API gateway, authentication, user and URL-shortening services with supporting infra (Postgres, Redis, Kafka/Zookeeper).

## Overview

- API Gateway: single entrypoint that proxies requests to internal services and performs JWT verification.
- Auth Service: issues tokens and manages authentication.
- User Service: user-related endpoints (profile, admin check).
- URL Service: creates short codes, resolves redirects, and stores URL metadata.
- Infra: Postgres, Redis, Kafka, Zookeeper used for persistence, caching and messaging.

Architecture and orchestration are defined in [docker-compose.yml](docker-compose.yml#L1-L200).

## Services & Ports (exposed)

- Gateway: 8000 -> proxies to other services and serves user-facing redirects (`/r/{short_code}`).
- Auth Service: 8001
- User Service: 8002
- URL Service: 8003
- Postgres: 5432
- Redis: 6379
- Zookeeper: 2181
- Kafka: 9092

These mappings are configured in [docker-compose.yml](docker-compose.yml#L1-L200).

## Quick Start (Docker)

Prerequisites: Docker and Docker Compose.

From the repository root run:

```bash
docker-compose up --build
```

The compose file mounts `./keys` into the gateway and auth service; ensure any required keys are placed there.

The Postgres initialization script is at [infra/postgres/init.sql](infra/postgres/init.sql#L1).

## Using the API (via Gateway)

All internal services are reachable through the gateway on port `8000`.

Examples:

- Login (auth):

```bash
curl -X POST http://localhost:8000/auth_service/login -d '{"username":"...","password":"..."}' -H 'Content-Type: application/json'
```

- Get current user (requires JWT; gateway forwards to user service):

```bash
curl -H "Authorization: Bearer <TOKEN>" http://localhost:8000/user_service/users/me
```

- Short URL redirect (public):

```bash
curl -v http://localhost:8000/r/<short_code>
```

## Development notes

- Gateway implementation: [gateway/app/main.py](gateway/app/main.py#L1-L200) — proxies and JWT verification.
- Auth service code: [services/auth_service/app](services/auth_service/app)
- URL service code: [services/url_service/app](services/url_service/app)
- User service code: [services/user_service/app](services/user_service/app)

If you work on a specific service you can run it individually by building its image or running Uvicorn directly from inside the service folder.

## Environment & Configuration

- The gateway reads service addresses from environment variables: `AUTH_SERVICE_URL`, `USER_SERVICE_URL`, `URL_SERVICE_URL` (defaults point to the docker service names).
- Keys are mounted from `./keys` into the containers.

## Notes

- Kafka is configured in the compose file and advertises its listener as `kafka:9092` for internal communication; if you need external access adjust `KAFKA_ADVERTISED_LISTENERS`.
- Healthchecks for Postgres are included in the compose file to ensure dependent services wait for DB readiness.

## Next steps / TODOs

- Add detailed API documentation (OpenAPI schemas) for each service.
- Add CI scripts and container image tags for production deployments.
