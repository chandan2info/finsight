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
- Identity creates PENDING_VERIFICATION user; successful verification moves to PENDING_SETUP and publishes UserEmailVerified.v1. Workspace provisions Personal workspace and OWNER membership; account becomes ACTIVE only after provisioning succeeds.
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

## Remaining gates before implementation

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
- Phase 0 remains open: reconcile the Library blueprint and approve Phase 1 repository/build/CI conventions and the foundation acceptance checklist.
- Phase 1 platform foundation has not started. No production application service, production database/migrations, live RabbitMQ topology, cloud resource or external financial-data integration is implemented.
- Phase 2 Identity/Workspace remains gated on detailed API/database/security contracts and approved frontend designs.
