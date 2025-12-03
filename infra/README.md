# Infrastructure

This folder holds deployment, configuration, and automation assets.

- `docker-compose.staging.yml`: staging stack with Traefik (TLS), backend, Celery worker/beat, PostGIS, Redis, and cAdvisor.
- `docker-compose.production.yml`: production stack using a prebuilt backend image with Celery worker/beat.
- `.env.staging` / `.env.production`: environment-specific values consumed by Compose (domains, TLS email, image tag, DB/Redis settings).
- `scripts/deploy-dev.sh`: placeholder deployment pipeline for the dev environment. Integrate cloud provider CLIs or IaC tooling when available.

## Staging / Production quickstart
1. Provision a VM with Docker + Docker Compose installed, and open ports 80/443.
2. Copy the repo to the host and set environment files:
   - `cp infra/.env.staging infra/.env.production` then edit domains, emails, and secrets.
3. For staging:
   - `cd infra && docker-compose -f docker-compose.staging.yml --env-file .env.staging up -d --build`
4. For production (expects `BACKEND_IMAGE` to be published):
   - `cd infra && docker-compose -f docker-compose.production.yml --env-file .env.production up -d`
5. Verify health: `curl -k https://<TRAEFIK_DOMAIN>/api/health` should return `{"status":"ok","ingestion_last_run":...}`.
6. Monitoring: cAdvisor runs on port 8080 within the private network; bind port-forward or add auth/reverse-proxying as needed to collect CPU/memory/uptime metrics into Prometheus/Grafana.
7. Ingestion: Celery Beat schedules `ingest_met_bulletins` every `INGESTION_SCHEDULE_MINUTES`; the worker uses Redis for broker/backend and stores data in Postgres.
