# FinSight Stage 0 Status

Status: WP-03 compatibility slice validated; WP-04 provisioning contract documented and approved; implementation contracts and production implementation remain open.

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

This is a proposed conservative candidate, not a locked baseline. Java 25, Node 24 and RabbitMQ 4.4 are retained rather than blindly downgraded. Official compatibility references and rationale are in `docs/architecture/TECHNOLOGY-COMPATIBILITY-VALIDATION.md`.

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
- Implementation, broker topology, retry/DLQ operational values and optional setup-status API remain pending.

## Remaining gates before implementation

1. WP-03 compatibility slice passed in final CI run 47300642537; broader production security, resilience, observability, load and deployment gates remain.
2. Implement and test the approved WP-04 contract; resolve the listed operational details before production deployment.
3. Finalise OpenAPI request/response/error contracts.
4. Finalise per-service database schemas and migration ownership.
5. Agree retention periods, deletion grace, legal holds, backup lifecycle, RPO and RTO before production.
6. Complete XIRR/cost-basis precision, rounding and test-fixture specifications.
7. Confirm Account Aggregator eligibility and partner model before direct FIU integration.

## Governance

Always read and synchronise with the complete `FinSight_Product_Architecture_Blueprint.md` in the ChatGPT Library before starting any FinSight development task. The Library document is the canonical source of truth. Do not drift product direction, architecture, scope, financial semantics or service boundaries without explicit approval.

## Current status

This repository is planning-only. No application service, production infrastructure, cloud resource, or external financial-data integration is implemented.
