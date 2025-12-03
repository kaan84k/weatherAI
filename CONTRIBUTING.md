# Contributing Guidelines

## Branching & Pull Requests
- Create feature branches from `main`.
- Keep PRs small and focused; add context in the description.
- Ensure CI (lint + tests) passes before requesting review.

## Development Workflow
- Install dependencies:
  - `npm ci`
  - `npm ci --prefix frontend`
  - `npm ci --prefix backend`
- Start local stack with Docker Compose:
  - Copy `.env` if customizing values, then run `docker-compose up --build`.
- Run gates locally:
  - `npm run lint`
  - `npm test`
- Update docs when changing structure, scripts, or deployment behavior.

## Code Style & Quality
- Add linters/test runners to each workspace as code arrives; keep `npm run lint` and `npm test` green.
- Prefer small, composable modules and clear naming.
- Include minimal comments for complex logic; keep noise low.

## Deployments
- Dev deploys run automatically on `main` via `.github/workflows/cd-dev.yml`, calling `infra/scripts/deploy-dev.sh`.
- Update the deploy script when infrastructure steps change and keep it idempotent.
