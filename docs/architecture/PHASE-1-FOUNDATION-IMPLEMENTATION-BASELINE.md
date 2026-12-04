# FinSight Phase 1 — Repository, Build, CI and Foundation Acceptance Baseline

**Status:** Approved for Phase 1 implementation (4 December 2026)  
**Date:** 4 December 2026  
**Applies to:** Phase 1 — Repository and Platform Foundation  
**Governing sources:** Architecture Blueprint v1.2, approved ADRs, approved event contracts, Phase-wise Development Execution Plan, and the locked technology matrix.

## 1. Purpose and governance

This document defines the implementation conventions and acceptance evidence for the Phase 1 platform foundation. It does not authorize business workflows, alter service boundaries, or waive Phase 2 Identity/Workspace contract and UX gates.

Phase 1 implementation may start only after this baseline is explicitly approved. Any deviation from the locked technology matrix or approved architecture requires an impact analysis and product-owner approval before implementation.

## 2. Locked technology baseline

Use the exact versions/lines recorded in `docs/architecture/TECHNOLOGY-COMPATIBILITY-VALIDATION.md`:

- Java 25 LTS; Spring Boot 4.1.3.
- Spring Cloud 2025.1.2; Gateway 5.0.2.
- Maven 3.10.2 through Maven Wrapper.
- Angular 22.2.7; TypeScript 6.0.3; RxJS 7.8.2.
- Node.js 24.15.0.
- PostgreSQL 17.12.
- RabbitMQ 4.4.x.
- Spring AMQP 4.1.3, classic AMQP 0.9.1.
- Flyway managed through the Spring Boot starter and PostgreSQL module.
- Playwright 1.57.0.

The compatibility workflow passed its recorded CI slice (run `47300642537`). This is not production certification. Exact RabbitMQ patch/image digest selection must be pinned in the infrastructure definition using an available supported 4.4 release; do not silently change the approved 4.4 line.

## 3. Repository conventions

- Use the approved monorepo layout: `frontend/finsight-web/`, `backend/`, `contracts/`, `infrastructure/`, and `docs/`.
- Backend services are independently buildable Maven modules with service-owned configuration and database credentials.
- A root Maven parent may centralize plugin/dependency management; service modules must not create cross-service domain dependencies.
- Use Maven Wrapper committed to the repository; CI and local instructions invoke the wrapper, not an assumed globally installed Maven.
- Frontend uses committed `package-lock.json`; CI uses `npm ci`, never `npm install` to mutate the lockfile.
- Pin Java, Node, Maven, browser and infrastructure versions in reproducible configuration. Prefer immutable container digests where the selected images provide them.
- Keep OpenAPI and event JSON Schemas under `contracts/`; validate them in CI.
- Keep service-specific migrations within the owning service. Do not create production migrations during foundation-only work.
- Do not add cross-service database access, foreign keys, or shared persistence entities.

## 4. Code quality and test conventions

- Backend: compile, unit tests, service-module test isolation, integration tests where infrastructure dependencies exist, static analysis/format checks when selected in the build baseline.
- Frontend: clean `npm ci`, Angular production build, unit tests, lint/format checks when selected, and Playwright browser smoke tests for foundation navigation/shell only.
- Contracts: run existing OpenAPI and JSON Schema validation on every relevant pull request.
- Repository hygiene: reject committed secrets, generated build output, untracked lockfile changes, and malformed whitespace/diff.
- Test names and fixtures must be deterministic; avoid real financial data and secrets.
- CI must use least-privilege/read-only permissions unless a narrowly scoped job requires more and is separately justified.

## 5. Local infrastructure conventions

- Docker Compose is the local development entry point for PostgreSQL and RabbitMQ.
- Use the locked PostgreSQL 17.12 and RabbitMQ 4.4 line.
- Health checks must gate dependent service startup; persist local data in named volumes and document a safe reset procedure.
- CI must execute the Compose stack, wait for both services to become healthy, verify PostgreSQL/RabbitMQ readiness and named volumes, exercise restart recovery, and tear down resources.
- Provide `.env.example` with placeholders only. Never commit credentials, API keys, certificates, or production endpoints.
- Local service database identities must be separate by service when service databases are introduced; no shared superuser application credentials.
- No production cloud resources, Kubernetes, public endpoints, or external financial-data provider integration in Phase 1.

## 6. Observability and runtime foundation

- Standardize health and readiness endpoints without claiming business readiness.
- Structured logs must include correlation identifiers and exclude credentials, tokens, personal financial data and secrets.
- Establish OpenTelemetry wiring only where validated by the compatibility spike; exporter endpoints and credentials are environment configuration.
- Do not create speculative business metrics or event consumers in this foundation phase.

## 7. Explicit Phase 1 scope boundary

In scope: repository structure, Maven parent conventions, Angular shell/foundation, CI, local PostgreSQL/RabbitMQ Compose setup, contract validation, developer documentation, environment examples, baseline health/logging/correlation/tracing wiring.

Out of scope: production registration/login, Workspace provisioning, financial CRUD APIs, production schemas/migrations, live RabbitMQ domain topology, account ingestion, investment calculations, AI workflows, cloud deployment, Kubernetes and Account Aggregator integration.

## 8. Phase 1 acceptance checklist

### Repository and reproducibility
- [ ] Clean clone follows documented setup without undocumented global tools.
- [ ] Maven Wrapper is pinned and works from a clean environment.
- [ ] Frontend installs from committed lockfile using `npm ci`.
- [ ] All required versions match the locked technology matrix.
- [ ] Repository layout matches the approved blueprint.

### Backend build foundation
- [ ] Root Maven build compiles.
- [ ] Each initial service module can be independently compiled and tested.
- [ ] Dependency/plugin versions are centrally managed without unmanaged overrides.
- [ ] Service modules remain independently deployable and have no cross-service domain dependency.
- [ ] No production domain endpoints or migrations are introduced.

### Frontend foundation
- [ ] Angular clean install, build and unit tests pass.
- [ ] Shared shell and routing foundation are documented and tested.
- [ ] No unapproved business journeys or page designs are implemented.

### Local infrastructure
- [ ] Docker Compose starts PostgreSQL and RabbitMQ reproducibly.
- [ ] Container health checks pass before dependent use.
- [ ] CI verifies PostgreSQL/RabbitMQ readiness, named volumes and restart recovery.
- [ ] Local data persistence and reset instructions are documented.
- [ ] No real secrets are committed.

### CI and contracts
- [ ] Pull-request CI runs backend compile/tests, frontend install/build/tests, contract validation, infrastructure startup/readiness checks and repository hygiene.
- [ ] Existing WP-04 OpenAPI/JSON Schema validation remains green.
- [ ] CI uses least-privilege permissions and committed lockfiles.
- [ ] Failure logs are actionable and do not expose secrets.

### Runtime, docs and security baseline
- [ ] Health/readiness, structured logging and correlation ID conventions are documented.
- [ ] OpenTelemetry wiring is reproducible where included.
- [ ] README explains prerequisites, setup, build, test, infrastructure start/stop and troubleshooting.
- [ ] Secret scanning / safe environment handling is documented.
- [ ] No production readiness claim is made from foundation CI alone.

**Phase 1 exit:** all applicable checklist items pass on a clean checkout, evidence is attached to the completion PR, and the product owner accepts the foundation. Phase 2 business implementation remains separately gated by approved backend contracts and frontend UX designs.

## 9. Phase 0 remaining closure items

- [ ] Reconcile ChatGPT Library blueprint with GitHub `master` v1.2 and verify content/version.
- [x] Approve this Phase 1 repository/build/CI/foundation baseline (4 December 2026).
- [x] Approve the Phase 1 acceptance checklist and entry/exit evidence (4 December 2026).
- [x] Lock the technology compatibility matrix (product-owner approval 4 December 2026).


## 10. Verified acceptance evidence update — 4 December 2026

Latest branch validation was executed by GitHub Actions from a clean checkout at commit `7d15dc38afe0584c9f8e201049156d5a10aa3ccf`:

- Run `47374796357` (push) and run `47374808623` (pull request) both completed successfully.
- Backend job passed using the committed Maven Wrapper and parent build.
- Frontend job passed `npm ci`, Angular production build and the foundation shell test.
- Hygiene job passed the configured diff whitespace and committed-local-`.env` checks.
- Infrastructure job passed Compose config validation, PostgreSQL/RabbitMQ startup and readiness, named-volume verification, restart/health recovery and teardown.
- These checks provide clean-runner reproducibility evidence for the commands exercised by CI. A separate manual developer-machine setup on macOS has not been observed in this session.

### Acceptance status after CI

| Acceptance item | Status | Evidence / limitation |
|---|---|---|
| Maven Wrapper and parent build | Verified in CI | Backend job success |
| Frontend clean install/build/test | Verified in CI | `npm ci`, `ng build`, `node --test` success |
| Compose configuration and runtime readiness | Verified in CI | PostgreSQL and RabbitMQ ready |
| Named volumes and restart recovery | Verified in CI | Infrastructure job success |
| Clean checkout execution | Verified for CI commands | GitHub Actions checkout and all jobs passed |
| Neutral Angular foundation shell | Verified | Shell test passes; no business journeys |
| Angular route foundation | Verified in CI | Minimal Angular Router with neutral home route and wildcard not-found route; tests cover router bootstrap and route definitions; no product journeys added |
| Local developer setup documentation | Partially verified | README and infrastructure commands exist; macOS developer-run not observed here |
| Health/logging/correlation conventions | Documented | See `PLATFORM-OBSERVABILITY-CONVENTIONS.md` |
| Runtime health/logging/correlation wiring | Deferred | No runnable business service exists in the parent-only backend |
| OpenTelemetry compatibility | Verified in isolated spike | OTLP/HTTP protobuf export test passed in run `47300369620`; not production instrumentation |
| Production observability deployment | Open / out of scope | Collector, sampling, retention, alerting and access controls require deployment decisions |
| WP-04 contract validation | Previously verified | Run `47362643036` passed OpenAPI and JSON Schema validation; no WP-04 contract changes in this acceptance update |
| Library blueprint reconciliation | Open | Library v1.1 versus GitHub v1.2 remains unresolved |
| Product-owner Phase 1 acceptance | Pending | Requires owner review of this evidence and remaining open items |

The minimal non-business route foundation is now implemented and verified. It contains only a neutral home route and wildcard not-found route. Authentication, workspace provisioning, financial feature pages and product navigation remain separately gated by approved contracts and UX designs.

The observability convention document specifies future service expectations without pretending that runtime instrumentation exists. Do not add a generic executable platform runtime or placeholder microservices to satisfy runtime checks.

**Phase 1 is not yet declared accepted.** The product owner must review the remaining open items and explicitly accept the foundation before Phase 2 business implementation.


### 11. Minimal Angular route foundation — verified 4 December 2026

- Added the approved Angular Router dependency at the locked Angular version 22.2.7.
- Root application now hosts a `RouterOutlet`; the route table maps the empty path to the neutral platform landing shell and all unknown paths to a not-found page.
- Not-found page includes a router link back to the platform home.
- Node tests cover router bootstrap, both route entries and the absence of authentication/workspace/product journeys in this foundation slice.
- CI run `47381691075` passed all four push jobs on commit `73c20a1c08806afe55f50cccfe45314e86705098`, including `npm ci`, Angular production build and both frontend tests.
- PR run `47381703840` passed all four jobs after retrying a transient Maven Wrapper checksum failure in its backend job. The retry passed without a backend source change. Review the final job status before relying on this as PR evidence.
- This completes the routing foundation requirement only; it does not constitute product journey or frontend UX acceptance.
