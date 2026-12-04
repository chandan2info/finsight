# FinSight Stage 0 Status

Status: Architecture direction approved; implementation contracts and compatibility validation remain open.

## Approved decisions

- Multi-tenant SaaS with workspace-owned financial accounts; Personal workspace first.
- India-first launch, expandable globally.
- Microservices with independently owned data stores and no cross-service database access.
- Angular frontend; Java / Spring Boot backend; Maven build.
- PostgreSQL; RabbitMQ as initial broker candidate.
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

Official-source assessment is documented in `docs/architecture/TECHNOLOGY-COMPATIBILITY-VALIDATION.md` and summarised in Blueprint §24.5.1.

- Component-level support is documented for the proposed Java 25 / Spring Boot 4.2 / Maven 3.10.2 and Angular 22 / Node 24.15+ / TypeScript 6.0 combinations.
- PostgreSQL 18 is listed as verified by Flyway; RabbitMQ Java clients list Java 25 support; Spring Boot 4.2 manages Spring AMQP 4.2.0.
- Spring Boot 4.2 changes RabbitMQ starter names and separates AMQP 0.9.1 and 1.0 options; the protocol/starter must be selected explicitly.
- **Spring Cloud Gateway remains blocked/provisional:** the official Spring Cloud compatibility table reviewed does not list a GA train for Spring Boot 4.2.
- Testcontainers 2.x API/dependency changes need a proof build.
- This was an official documentation review only. No application build or integration/E2E test has passed. The full technology matrix remains unlocked.
- The inspected environment has Java 21.0.12.1, no Maven, Node 22.16.0, npm 10.9.2, no Docker, and Git 2.47.3.

## Remaining gates before implementation

1. Resolve Spring Cloud Gateway compatibility for Spring Boot 4.2, or obtain explicit approval for an alternative.
2. Execute a reproducible compatibility spike with JDK 25, Maven Wrapper, Node 24.15+, Docker, PostgreSQL 18, RabbitMQ 4.x, Flyway, Spring AMQP, Angular and Playwright.
3. Finalise Identity-to-Workspace provisioning-completion contract and event schemas.
4. Finalise OpenAPI request/response/error contracts.
5. Finalise per-service database schemas and migration ownership.
6. Agree retention periods, deletion grace, legal holds, backup lifecycle, RPO and RTO before production.
7. Complete XIRR/cost-basis precision, rounding and test-fixture specifications.
8. Confirm Account Aggregator eligibility and partner model before direct FIU integration.


2. Finalise Identity-to-Workspace provisioning-completion contract and event schemas.
3. Finalise OpenAPI request/response/error contracts.
4. Finalise per-service database schema and migration ownership.
5. Agree retention periods, deletion grace, legal holds, backup lifecycle, RPO and RTO before production.
6. Complete XIRR/cost-basis precision, rounding and test-fixture specifications.
7. Confirm Account Aggregator eligibility and partner model before direct FIU integration.

## Governance

Always read and synchronise with the complete `FinSight_Product_Architecture_Blueprint.md` in the ChatGPT Library before starting any FinSight development task. The Library document is the canonical source of truth. Do not drift product direction, architecture, scope, financial semantics or service boundaries without explicit approval.

## Current status

This repository is planning-only. No application service, production infrastructure, cloud resource, or external financial-data integration is implemented.
