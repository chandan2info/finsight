# FinSight

Complete Financial Intelligence Platform — India first, expandable globally.

## Project status

Stage 0 architecture and product blueprint approved. See `docs/architecture/FinSight_Product_Architecture_Blueprint.md` for the governing source of truth.

The repository currently contains planning, architecture, API/event contracts and validation workflows. Production application services and frontend have not yet been implemented.

## Architecture baseline

- Frontend: Angular
- Backend: Java / Spring Boot
- Build: Maven
- Database: PostgreSQL
- Messaging: RabbitMQ (initial broker candidate)
- Deployment: managed Docker; Docker Compose for local development
- API contracts: OpenAPI 3

Technology patch versions and cross-library compatibility must be explicitly reviewed and locked before implementation scaffolding depends on them. See the technology compatibility assessment and the Phase-wise Development Execution Plan.

## Governance

Read the architecture blueprint and relevant ADRs/contracts before every implementation task. Do not alter product scope, service boundaries, financial semantics, data ownership, API/event contracts, security decisions or milestone priorities without an explicit decision.

Use contract-first, phase-wise delivery. A capability may enter implementation only after its relevant contract entry gate is satisfied. Future-phase contracts can be finalised in parallel with the current phase; they must not be guessed in code.

## Development roadmap

The approved delivery sequencing and per-phase entry/exit criteria are maintained in:

- `docs/architecture/PHASE-WISE-DEVELOPMENT-EXECUTION-PLAN.md`

The Phase-wise Development Execution Plan is approved and merged. Mandatory backend-contract and frontend-design gates apply phase by phase.

Immediate next steps:
1. Reconcile the canonical Library blueprint with GitHub v1.2.
2. Close Phase 0: approve Phase 1 repository/build/CI conventions and explicitly decide whether to lock the candidate technology matrix.
3. Prepare the Phase 1 foundation implementation scope and acceptance checklist.
4. Finalise WP-04 detailed Identity/Workspace API/database contracts and UI/UX designs in parallel.
5. Begin Identity/Workspace implementation only after Phase 1 acceptance and both Phase 2 readiness gates.
