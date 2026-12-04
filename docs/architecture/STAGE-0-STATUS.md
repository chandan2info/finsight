# FinSight Stage 0 Status

Status: WP-03 compatibility slice validated; WP-04 provisioning contract and six implementation decisions approved; detailed OpenAPI/DB contracts and production implementation remain open.

## Approved decisions

- Multi-tenant SaaS with workspace-owned financial accounts; Personal workspace first.
- India-first launch, expandable globally.
- Microservices with independently owned data stores and no cross-service database access.
- Angular frontend; Java / Spring Boot backend; Maven build.
- PostgreSQL; RabbitMQ as initial broker.
- Managed Docker deployment; Kubernetes not required initially.
- Docker Compose for local infrastructure.
- Private S3-compatible object storage.
- OpenTelemetry-based observability.
- Email verification mandatory before login.
- Identity creates PENDING_VERIFICATION user; successful email verification moves to PENDING_SETUP. The user then submits the post-verification setup form; Identity validates and persists country, preferred base currency and workspace display name and atomically writes UserEmailVerified.v1 to its outbox. Workspace provisions Personal workspace and OWNER membership; Identity marks the user ACTIVE only after consuming the committed PersonalWorkspaceProvisioned.v1 completion event.
- Short-lived JWT access tokens and rotating opaque refresh tokens in Secure, HttpOnly cookies; access token held in Angular memory.
- Investment analytics methodology baseline: XIRR primary money-weighted return, absolute return complementary; traceable calculation/data versions and data completeness disclosures.
- Security, export, deletion, retention, audit and backup controls as specified in ADR-010; exact periods remain open.

## WP-03 technology compatibility assessment — 4 December 2026

The original newest-candidate spike exposed two CI defects: an unpublished Angular package version and a Flyway migration auto-configuration issue. The isolated spike is revised to test Spring Boot 4.1.3 / Spring Cloud 2025.1.2 / Gateway 5.0.2, Angular 22.2.7 / TypeScript 6.0.3, PostgreSQL 17.12, RabbitMQ 4.4, Java 25, Node 24.15 and Maven 3.10.2.

This technology matrix was explicitly approved and locked by the product owner on 4 December 2026. Compatibility CI evidence is recorded below; production-readiness gates remain separate. Java 25, Node 24 and RabbitMQ 4.4 are retained rather than blindly downgraded. Official compatibility references and rationale are in `docs/architecture/TECHNOLOGY-COMPATIBILITY-VALIDATION.md`.

- Angular 22 officially supports Node 24.15 and TypeScript 6.0; selected 22.2.7 avoids the unavailable 22.3.2 package.
- Spring Cloud 2025.1.2 is compatible with Spring Boot 4.1.x; Gateway is 5.0.2.
- PostgreSQL 17.12 remains supported through November 2029.
- RabbitMQ 4.4 is retained because its support horizon is longer than 4.3.
- CI run 47300369620 passed all four jobs: backend integration, Angular install/build and Playwright, Testcontainers 2.0.5 PostgreSQL, and OpenTelemetry 1.68.0 OTLP export. The generated `package-lock.json` was committed as `df9a2ec8cd9bccc782a7c06b7752e2e9b804b3ce`; `npm ci` and Playwright passed in that run. The final workflow uses the committed lockfile with read-only permissions; all four jobs passed in PR CI run 47300642537.
- CI pins TypeScript 6.0.3, and `package-lock.json` is committed. The final workflow uses read-only permissions and `npm ci` directly; all four jobs passed in PR CI run 47300642537.

## WP-04 Identity–Workspace provisioning contract — approved direction

- Completion is event-driven: Workspace publishes `PersonalWorkspaceProvisioned.v1` through its transactional outbox; Identity consumes it through its inbox.
- `UserEmailVerified.v1` triggers Workspace provisioning; `UserRegistered.v1` remains registration-only.
- Workspace creates one Personal workspace and OWNER membership atomically, then emits `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1`.
- Identity activates the user only after the completion event is committed. No login or token issuance while the user is `PENDING_VERIFICATION` or `PENDING_SETUP`.
- Contract: `docs/architecture/WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`.
- Payload schemas: `contracts/events/identity-workspace-provisioning/`.
- Six WP-04 implementation decisions are approved and recorded in `docs/architecture/WP-04-IMPLEMENTATION-DECISIONS.md`; implementation sequence is in `docs/architecture/WP-04-IMPLEMENTATION-PLAN.md`.
- Approved: dedicated Workspace `personal_workspace_provisioning` table; durable topic exchanges/consumer queues/manual ack/publisher confirms/consumer-specific retry and DLQ; five retry delays (5s, 30s, 2m, 10m, 30m); setup-status endpoint with opaque scoped continuation token and 2s/5s/10s polling capped at 2m; post-verification country/currency selection with editable `IN`/`INR` and `Personal` defaults; shared versioned JSON Schema event envelope and format assertions.
- Still required before production: exact continuation-token TTL; DLQ/outbox retention and alert thresholds; RabbitMQ quorum queue resource validation; detailed OpenAPI and database schemas/migrations; executable schema/contract/integration/security/failure-injection tests.

## Remaining gates before Phase 2 business implementation

1. WP-03 compatibility slice passed in final CI run 47300642537; broader production security, resilience, observability, load and deployment gates remain.
2. Finalise WP-04 OpenAPI and database contracts/migrations, then implement the approved sequence and pass contract, integration, failure-injection and security tests. Set and validate token TTL, retention, alert thresholds and RabbitMQ resource sizing before production.
3. Finalise OpenAPI request/response/error contracts.
4. Finalise per-service database schemas and migration ownership.
5. Agree retention periods, deletion grace, legal holds, backup lifecycle, RPO and RTO before production.
6. Complete XIRR/cost-basis precision, rounding and test-fixture specifications.
7. Confirm Account Aggregator eligibility and partner model before direct FIU integration.

## Governance

Read the complete `docs/architecture/FinSight_Product_Architecture_Blueprint.md` from GitHub `master` and the relevant ADRs/contracts before every task. GitHub `master` v1.2 is the verified working baseline while the ChatGPT Library copy (last verified v1.1) remains unreconciled. Reconcile the Library copy before treating it as current. Do not drift product direction, architecture, scope, financial semantics or service boundaries without explicit approval.

## Current status — 4 December 2026

- PR #4, `docs: add phase-wise development execution plan`, was squash-merged to `master` as `c40e3ea8650f7aba6fdb09b3c0124fa24628853d`.
- The plan is approved for execution. Mandatory phase-wise backend contract and frontend UI/UX design gates are recorded in §9.
- The approved technology matrix is locked for Phase 1 scaffolding. Compatibility CI run `47300642537` passed all four jobs; broader production security, resilience, load and deployment gates remain.
- Phase 0's Library blueprint reconciliation remains open. Phase 1 repository/build/CI conventions and foundation acceptance baseline have been explicitly approved.
- Phase 1 platform foundation is in progress on `feature/phase-1-platform-foundation` (PR #7, open draft). Its Maven parent, Angular shell, pinned wrapper/lockfile, PostgreSQL/RabbitMQ Compose definitions, naming conventions and foundation CI are implemented. Latest inspected head: `00904ca53ee0e12c9f6df49c7dee98c08693d09a`; CI run `47372820334` passed backend, frontend and hygiene jobs. Clean-host Compose runtime/health validation and remaining Phase 1 acceptance evidence are outstanding. No production business service, production database schema/migration, live RabbitMQ domain topology, cloud resource or external financial-data integration is implemented.
- Phase 2 Identity/Workspace remains gated on detailed API/database/security contracts and approved frontend designs.


## Phase 1 foundation implementation update — 4 December 2026

- Approved Phase 1 baseline: `docs/architecture/PHASE-1-FOUNDATION-IMPLEMENTATION-BASELINE.md`.
- Active implementation PR: #7 `feature/phase-1-platform-foundation`, open draft, not merged.
- Verified head: `00904ca53ee0e12c9f6df49c7dee98c08693d09a`.
- Implemented: parent-only Maven build and verified wrapper pins, Angular foundation shell and npm lockfile, PostgreSQL 17.12/RabbitMQ 4.4 Compose definitions, backend naming conventions, developer documentation and least-privilege foundation CI.
- Latest PR CI run `47372820334`: backend, frontend install/build/test and hygiene all passed.
- Compose configuration was structurally reviewed, but Docker runtime startup and health were not tested in the available environment. The PR description explicitly records this limitation.
- Remaining Phase 1 acceptance evidence: clean-checkout reproducibility, real Compose readiness/persistence/reset, applicable frontend shell/routing checks, and documented runtime health/logging/correlation/OpenTelemetry conventions.
- The Phase 1 parent-only backend intentionally has no real service modules; do not add placeholders.
- This update supersedes earlier statements in this status file that Phase 1 has not started or its repository/build/CI baseline is awaiting approval.


## Phase 1 infrastructure CI update — 4 December 2026

- Current foundation CI run `47373997733` passed all four jobs: backend, frontend, hygiene and infrastructure.
- The infrastructure job validated Compose configuration, started PostgreSQL and RabbitMQ, verified both services' readiness, checked named persistent volumes, exercised restart/health recovery and completed teardown.
- This provides CI-hosted runtime evidence for the local infrastructure baseline. It is not production-readiness certification and does not, alone, constitute Phase 1 acceptance.
- Remaining Phase 1 gates: clean-checkout reproducibility and documented setup, applicable Angular shell/routing acceptance, runtime health/structured logging/correlation/OpenTelemetry conventions and evidence, WP-04 contract workflow confirmation, Library blueprint reconciliation, and explicit product-owner acceptance.
- Phase 2 review checklist: `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-GATE-MATRIX.md`. It is preparation only; no Phase 2 production implementation is authorised.
- PR #7 remains open and draft. Keep it unmerged until Phase 1 acceptance and explicit owner approval.


## Phase 1 acceptance evidence review — 4 December 2026

- Re-inspected the Angular shell, package lock, backend parent POM, Compose configuration, README and CI workflow.
- Runs `47374796357` (push) and `47374808623` (PR) passed all four jobs on the previously inspected head: backend, frontend, hygiene and infrastructure, including Compose runtime readiness, named volumes and restart recovery.
- Added `docs/architecture/PLATFORM-OBSERVABILITY-CONVENTIONS.md` and linked it from the repository README. It defines future service health/readiness, structured logs, W3C trace context, correlation IDs and OpenTelemetry expectations; it does not claim runtime instrumentation exists.
- The isolated OpenTelemetry OTLP export compatibility probe passed previously in run `47300369620`.
- Added a minimal Angular Router foundation: neutral home route, wildcard not-found route and return-home link. CI run `47381691075` passed the frontend `npm ci`, production build and route/shell tests. No business journeys or speculative product pages were added.
- Runtime health/logging/tracing implementation remains deferred until an approved runnable service exists. No generic platform runtime or placeholder services should be introduced.
- CI demonstrates reproducible clean-runner commands; manual setup on the user's macOS host has not been performed in this session.
- Phase 1 acceptance baseline now records each verified item and open gap. Library blueprint reconciliation (Library v1.1 vs GitHub v1.2) and product-owner acceptance remain open.
- Phase 1 must not be marked accepted and Phase 2 production implementation must not begin until the product owner resolves the remaining acceptance items and explicitly accepts the foundation.


## Angular routing foundation resolved — 4 December 2026

The product owner approved proceeding with the minimal non-business route foundation. It is implemented on `feature/phase-1-platform-foundation` and verified by CI. The route layer is deliberately limited to the neutral home page and not-found fallback. Product screens remain gated by their own contracts and UX approval.

- Push run `47381691075`: all four jobs passed.
- PR run `47381703840`: all four jobs passed after a retry of a transient backend Maven Wrapper checksum failure; the retry succeeded without source changes.
- Route implementation commit: `4568b8a08ec61a5b98cbbed3d4dea7833f0b16a5`.
- Test assertion correction: `73c20a1c08806afe55f50cccfe45314e86705098`.

Phase 1 remains pending manual macOS setup evidence if required by the product owner, and explicit product-owner acceptance. Runtime service observability is deferred until an actual runnable service exists.


## Phase 1 product-owner acceptance and Phase 2 engineering standard — 4 December 2026

- Product owner explicitly accepted Phase 1 on 4 December 2026. This closes the explicit product-owner acceptance item; it does not imply that Phase 2 API/database/security/messaging/UX gates are complete.
- Phase 1 CI run `47373997733` passed backend, frontend, hygiene and Docker Compose infrastructure jobs, including PostgreSQL/RabbitMQ readiness, named volumes and restart recovery.
- Manual local setup on the user's macOS machine was not performed in this session and is not claimed.
- Project-wide Java/Spring Boot and Angular coding conventions are documented in `docs/engineering/ENGINEERING-CODING-STANDARDS.md`. The backend service/package structure remains governed by `docs/architecture/BACKEND-MODULE-AND-JAVA-NAMING-CONVENTIONS.md`.
- The product owner approved the engineering coding standard on 4 December 2026; it is mandatory for new Phase 2 code. Backend remains a parent-only Maven foundation; no production Identity/Workspace service code is claimed.
- Phase 2 production coding still requires completion and approval of the Identity/Workspace API, database, security/privacy, messaging/operations, frontend UX and executable test gates in `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-GATE-MATRIX.md`.


## Phase 2 API contract drafting — 4 December 2026

- Added proposed Identity OpenAPI 3.1 contract `contracts/openapi/identity-v1.yaml` for registration, verification, setup, authentication and session operations.
- Added proposed Workspace OpenAPI 3.1 contract `contracts/openapi/workspace-v1.yaml` for authenticated workspace list/detail reads.
- Added `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-API-CONTRACT-REVIEW.md` with the unresolved decisions required for product/security/service-owner approval.
- Updated the WP-04 contract validator to validate the two new OpenAPI documents as well as the existing setup proposal. CI status must be verified on the current branch head.
- These are contract proposals only. No production service code, endpoints, migrations or gateway routes are claimed.
