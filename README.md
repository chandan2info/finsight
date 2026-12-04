# FinSight

Complete Financial Intelligence Platform — India first, expandable globally.

## Project status

Stage 0 architecture and product blueprint approved. See `docs/architecture/FinSight_Product_Architecture_Blueprint.md` for the governing source of truth.

## Current scope

This repository currently contains planning and architecture artefacts only. Application services have not yet been implemented.

## Architecture baseline

- Frontend: Angular
- Backend: Java / Spring Boot
- Build: Maven
- Database: PostgreSQL
- Messaging: RabbitMQ (initial broker candidate)
- Deployment: managed Docker; Docker Compose for local development
- API contracts: OpenAPI 3

Technology patch versions and cross-library compatibility remain subject to a validation spike.

## Governance

Read the architecture blueprint before every implementation task. Do not alter product scope, service boundaries, financial semantics, data ownership, API/event contracts, or milestone priorities without an explicit decision.

## Next work

1. Validate the proposed technology matrix.
2. Finalise Identity–Workspace provisioning and event contracts.
3. Complete service API and database contract specifications.
4. Begin Milestone 1 implementation only after those gates are satisfied.
