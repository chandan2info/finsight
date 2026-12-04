# FinSight Stage 0 Status

Status: Architecture direction approved; implementation contracts and executable compatibility validation remain open.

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
- The initial four-job CI run passed backend integration, Testcontainers 2.0.5 PostgreSQL and OpenTelemetry 1.68.0 OTLP export. Angular install/build passed; the lockfile commit step failed due Git safe-directory ownership, so Playwright was skipped. Workflow correction is committed and rerun pending.
- CI pins TypeScript 6.0.3 and runs `npm ci`. Committing the generated lockfile is being automated; the first attempt failed due Git safe-directory ownership. A committed lockfile and successful Playwright rerun remain required.

## Remaining gates before implementation

1. Complete reproducible compatibility validation: backend, Testcontainers 2.x and OTLP export probes have passed; commit the npm lockfile, pass `npm ci`, Angular build and Playwright on the final branch head.
2. Finalise Identity-to-Workspace provisioning-completion contract and event schemas.
3. Finalise OpenAPI request/response/error contracts.
4. Finalise per-service database schemas and migration ownership.
5. Agree retention periods, deletion grace, legal holds, backup lifecycle, RPO and RTO before production.
6. Complete XIRR/cost-basis precision, rounding and test-fixture specifications.
7. Confirm Account Aggregator eligibility and partner model before direct FIU integration.

## Governance

Always read and synchronise with the complete `FinSight_Product_Architecture_Blueprint.md` in the ChatGPT Library before starting any FinSight development task. The Library document is the canonical source of truth. Do not drift product direction, architecture, scope, financial semantics or service boundaries without explicit approval.

## Current status

This repository is planning-only. No application service, production infrastructure, cloud resource, or external financial-data integration is implemented.
