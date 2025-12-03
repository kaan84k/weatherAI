# WeatherAI Monorepo

Repo scaffold for the WeatherAI platform with frontend, backend, and infrastructure workspaces plus CI/CD automation.

## Structure
- `frontend/` — UI application (scripts stubbed for now).
- `backend/` — API/services layer (scripts stubbed for now).
- `infra/` — deployment and configuration assets (`scripts/deploy-dev.sh` placeholder).
- `.github/workflows/` — CI (lint/tests on PRs) and CD (dev deploy on `main`) workflows.
- `docker-compose.yml` — local stack with FastAPI backend, PostGIS, and Redis.
- `.env` — environment variables consumed by Compose (defaults provided for local dev).
- `infra/docker-compose.staging.yml` / `infra/docker-compose.production.yml` — staging/prod stacks with Traefik TLS, backend, PostGIS, Redis, and cAdvisor.
- Celery worker + beat run alongside the backend to power scheduled ingestion.

## Getting Started
1. Install Node.js 18+.
2. Install dependencies:
   - `npm ci`
   - `npm ci --prefix frontend`
   - `npm ci --prefix backend`
3. Run quality gates:
   - `npm run lint`
   - `npm test`

## CI/CD
- CI: `.github/workflows/ci.yml` runs lint and tests on every pull request.
- CD: `.github/workflows/cd-dev.yml` triggers on `main` (and manual runs) to execute `infra/scripts/deploy-dev.sh` as the dev deployment entrypoint. Replace the script contents with real cloud/IaC steps when ready.

## Environments
- Local: `docker-compose up --build` uses `.env` to start backend, Celery worker/beat, PostGIS, and Redis.
- Staging: `docker-compose -f infra/docker-compose.staging.yml --env-file infra/.env.staging up -d --build` (requires Traefik domain + email set).
- Production: `docker-compose -f infra/docker-compose.production.yml --env-file infra/.env.production up -d` with `BACKEND_IMAGE` set to your published backend image.
- Health check: `https://<domain>/api/health` routed via Traefik; backend also responds on `/health` internally.
- Monitoring: cAdvisor runs with CPU/memory/uptime metrics at port 8080 (keep private or front it with auth + TLS).

## Ingestion (MET bulletins)
- Scheduled via Celery Beat every `INGESTION_SCHEDULE_MINUTES` (default 5); worker executes `app.tasks.ingest_met_bulletins`.
- Configure source via `.env` values:
  - `MET_SOURCE_URL` (leave blank to use placeholder payloads until real endpoint is set),
  - `SOURCE_NAME`,
  - `REDIS_URL` (broker/backend) and `DATABASE_URL` for persistence.
- Raw items are stored in `raw_items` with `source`, `url`, `payload`, `fetched_at`, and `ingested_at`.

## Next Steps
- Add real app code and replace placeholder lint/test commands with your chosen tools (e.g., ESLint, Jest, Vitest).
- Wire `infra/scripts/deploy-dev.sh` to your target dev environment (Terraform/Cloud CLI/Helm).
- Extend the FastAPI backend and connect to Postgres/Redis using the URLs provided in `.env`.
