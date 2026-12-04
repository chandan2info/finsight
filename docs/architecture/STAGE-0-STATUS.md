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

## Remaining gates before implementation

1. Validate technology versions and cross-library compatibility.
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
