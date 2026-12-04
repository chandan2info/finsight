# FinSight — Phase-wise Development Execution Plan

**Status:** Approved for execution on 4 December 2026  
**Baseline:** Architecture Blueprint v1.2 on `master`; WP-04 decisions approved  
**Planning principle:** Contract-first, phase-wise implementation with parallel contract finalisation  
**Scope of this document:** Delivery sequencing and governance only. It does not approve new product scope, service boundaries, technology versions, security parameters, or financial semantics.

## 1. Objective

Move FinSight from its approved architecture and contract baseline into incremental, testable product implementation without waiting for every future-phase detail and without allowing implementation to invent unresolved contracts.

The project will use **contract gates**: a capability may enter implementation only when the contracts and decisions that materially affect that capability are reviewed and approved. Future-phase contracts may be developed in parallel with the current phase.

## 2. Governing sources and precedence

1. `docs/architecture/FinSight_Product_Architecture_Blueprint.md` — product and architecture source of truth.
2. Approved ADRs and domain-specific contracts.
3. Approved WP-04 decisions and contracts.
4. This execution plan — sequencing, gates and delivery controls only.

If this plan conflicts with the blueprint or an approved ADR, the blueprint/ADR wins. A conflict or material gap must be raised for explicit product-owner decision; do not silently resolve it in code.

The GitHub `master` blueprint v1.2 is the verified working baseline while the ChatGPT Library copy remains unreconciled. Do not treat the older Library copy as a newer authority.

## 3. Delivery strategy

### 3.1 Contract-first, phase-wise

- Finalise product-wide invariants before they are needed by the first implementation.
- Finalise detailed API, database, event, security and acceptance contracts immediately before the phase that consumes them.
- Implement one vertical capability at a time, including backend, frontend where in scope, persistence, observability and tests.
- Do not build speculative interfaces or schemas for distant phases merely to make the repository look complete.
- Revisit an approved contract only through an explicit change proposal documenting compatibility, migration, data and downstream impact.

### 3.2 Parallel work lanes

| Lane | Work | Rule |
|---|---|---|
| A — Current implementation phase | Build and verify the currently approved phase | Only work whose entry gate is satisfied |
| B — Next-phase contracts | Finalise contracts for the next dependent capability | Must not silently change current implementation |
| C — Cross-cutting readiness | Security, privacy, retention, backup, observability, deployment and regulatory evidence | Close before the affected production-readiness gate |

Parallelism means documentation and implementation can progress together; it does not mean dependent production code can bypass an unresolved contract.

## 4. Phase roadmap

### Phase 0 — Architecture and contract readiness

**Purpose:** Establish a controlled baseline for implementation.

**Existing verified foundation**
- Product/architecture blueprint v1.2 is on GitHub `master`.
- WP-04 provisioning decisions have been approved.
- Shared event envelope and WP-04 schemas/OpenAPI validation are present.
- WP-03 compatibility probes passed their recorded CI checks; this is not production certification.

**Remaining work**
- Reconcile the canonical Library blueprint with the GitHub v1.2 copy.
- Technology compatibility matrix explicitly approved and locked on 4 December 2026; use it for Phase 1 scaffolding.
- Define service API/database contract conventions and service template requirements.
- Approve the Phase 1 repository/build/CI/container conventions and foundation acceptance checklist.
- Continue WP-04 detailed API/security/database review in parallel with Phase 1 planning.
- Keep unresolved production-only values visible with owners and target gates.

**Exit criteria**
- Governing blueprint and ADRs identified and version-aligned.
- Phase 1 architecture and build conventions approved.
- Technology versions used by generated build files explicitly approved and locked.
- Phase 1 acceptance criteria and CI gates agreed.
- No unresolved product/architecture conflict affecting Phase 1.

### Phase 1 — Repository and platform foundation

**Purpose:** Create the maintainable monorepo and repeatable local/CI development platform. This phase does not implement complete business workflows.

**Scope**
- Establish the blueprint-aligned monorepo layout: `frontend/finsight-web`, `backend/` service folders, `contracts/`, `docs/`, and shared validation/build assets as justified by the approved blueprint.
- Create Maven parent/build conventions and independently buildable service-module conventions.
- Create the Angular application foundation.
- Establish shared code-quality, formatting, test and dependency-management conventions without creating cross-service domain coupling.
- Add CI for backend compilation/tests, frontend install/build/tests, contract validation and repository hygiene.
- Add local Docker Compose infrastructure for PostgreSQL and RabbitMQ using approved/pinned versions; do not provision production cloud resources.
- Add service-local database configuration patterns and least-privilege credential separation; do not add cross-service database access.
- Add baseline health/readiness, structured logging, correlation ID and OpenTelemetry wiring conventions where validated.
- Add local developer documentation, environment examples and safe secret handling. No real secrets in Git.

**Out of scope**
- No production registration/login workflow.
- No live Identity–Workspace provisioning.
- No speculative financial domain CRUD endpoints.
- No production cloud deployment, Kubernetes, Account Aggregator connection or real financial data ingestion.
- No executable Flyway migrations until the actual service modules, schema ownership and migration baselines are established.

**Entry gate**
- Phase 0 exit criteria satisfied.
- Technology versions and repository conventions approved.
- No unresolved choice that would force a repository-wide rebuild.

**Exit criteria**
- Clean checkout can build using documented commands.
- Backend parent build and each initial service module can be independently compiled/tested.
- Angular clean install/build/test works from lockfile.
- Local infrastructure starts reproducibly and health checks pass.
- CI runs required checks on pull requests.
- Contract validation remains green.
- No credentials/secrets are committed.
- Documentation explains how to start, test and troubleshoot the foundation.

### Phase 2 — Identity and Workspace

**Purpose:** Deliver secure user lifecycle and Personal workspace provisioning.

**Scope**
- Identity registration, email verification, post-verification setup, login/session lifecycle and authentication.
- Workspace creation, Personal workspace, OWNER membership and workspace membership/permission foundations.
- Approved WP-04 event-driven provisioning and completion lifecycle.
- Service-owned PostgreSQL schemas, Flyway migrations, inbox/outbox, dispatchers and RabbitMQ topology.
- Angular registration/setup/login experience and safe setup-pending state.
- API gateway/BFF integration as specified by approved contracts.

**Required contracts before implementation**
- Final Identity and Workspace OpenAPI request/response/error definitions.
- Final Identity and Workspace DB schemas, constraints, indexes and ordered migration plan.
- Continuation token TTL, delivery, storage, expiry and security requirements.
- Email verification token lifecycle, email normalization and user-state mapping.
- Refresh/session/token security contract and CSRF behaviour.
- RabbitMQ topology, retry/DLQ/redrive operational settings and resource validation.
- Supported ISO country/currency allowlists and workspace display-name validation.
- Outbox/inbox retention, operational alerting and stuck-provisioning reconciliation expectations.

**Entry gate**
- Phase 1 complete.
- WP-04 detailed contracts reviewed and approved.
- Security-sensitive open decisions resolved for implementation.
- Migration baselines inspected before SQL is authored.

**Exit criteria**
- Registration → verification → setup → Workspace provisioning → Identity activation E2E passes.
- Duplicate, retry, redelivery, crash-window, invalid-event and DLQ scenarios tested.
- User cannot log in or receive normal tokens before ACTIVE.
- Workspace isolation and role/permission enforcement tested server-side.
- No cross-service DB access or foreign keys.
- Security, audit and failure-recovery tests pass.

### Phase 3 — Account and Import

**Purpose:** Establish financial account registry and trusted source-data ingestion.

**Scope**
- Account Service and Import Service contracts, data ownership and persistence.
- Bank and credit-card account registration.
- Secure statement upload and private object storage abstraction.
- Import jobs, parser/extraction lifecycle, source records and provenance.
- Review, correction, duplicate detection and import status.
- Workspace-scoped access and audit trail.

**Required contracts before implementation**
- Account types and account identity/uniqueness policy.
- Supported file formats and statement parsing contract.
- Original-file storage, encryption, access, retention and deletion lifecycle.
- Source-record provenance and immutable/raw-data policy.
- Import idempotency, duplicate resolution, review and correction semantics.
- API/event contracts and service-owned DB schemas.

**Exit criteria**
- Supported sample statements import reproducibly.
- Every normalized record traces to source file/import/record.
- Duplicate imports do not duplicate financial facts.
- Invalid/partial imports are recoverable and visible.
- Workspace isolation, file authorization and audit tests pass.

### Phase 4 — Transaction Intelligence

**Purpose:** Normalize, classify, match and reconcile financial transactions.

**Scope**
- Transaction Service APIs, schema and processing.
- Transaction normalization and classification workflow.
- Transfers, card purchases, card bill settlements, refunds/reversals and broker funding classification.
- Duplicate detection, matching and reconciliation.
- User review/correction and audit history.

**Required contracts before implementation**
- Transaction canonical model and sign/direction conventions.
- Category and classification taxonomy, confidence and review rules.
- Matching/deduplication identity and idempotency policy.
- Transfer and card settlement semantics.
- Reconciliation equations, tolerances and exception workflow.
- Provenance and correction/audit contracts.

**Exit criteria**
- Financial semantic fixtures pass, including transfer/card/investment non-expense cases.
- Reconciliation equations and duplicate controls pass.
- Classification changes are auditable and reversible as specified.
- Data lineage and workspace authorization are verified.

### Phase 5 — Investment and Market Data

**Purpose:** Deliver investment records, valuations and reproducible performance analytics.

**Scope**
- Investment transactions, holdings, instruments and corporate actions.
- Market Data ingestion and historical NAV/price/benchmark data.
- Valuation and performance calculations for supported mutual funds, stocks and ETFs.
- XIRR as primary return methodology; absolute return complementary.
- Data completeness and calculation provenance.

**Required contracts before implementation**
- Instrument identity and market-data source policy.
- Transaction types, units, fees, taxes, corporate action and dividend treatment.
- Cost-basis methodology and rounding/precision.
- XIRR cash-flow construction, numerical solver behaviour and edge cases.
- Price/NAV freshness, missing-data and valuation-date rules.
- Independent expected-value fixtures and calculation versioning.

**Exit criteria**
- Independently verified calculation fixtures pass.
- XIRR handles irregular dated cash flows and disclosed incomplete history.
- Corporate actions/dividends do not double count value or income.
- Historical calculations are reproducible from retained input/calculation versions.

### Phase 6 — Analytics and Planning

**Purpose:** Consolidate validated financial facts into complete financial position, insights and planning.

**Scope**
- Cash flow, savings rate, spending patterns and recurring payments.
- Net worth and historical snapshots.
- Portfolio and consolidated analytics.
- Budgets, goals, emergency fund, loan scenarios and forecasting.
- Assumption-driven what-if and retirement/financial independence estimates for available data.

**Required contracts before implementation**
- Metric definitions, aggregation periods and treatment of incomplete data.
- Snapshot/version and recalculation policy.
- Forecast assumptions, scenario boundaries and disclosure rules.
- Budget/goal lifecycle and user-edit semantics.
- Cross-service data access via approved APIs/events/read models, never direct DB joins.

**Exit criteria**
- Metrics reconcile to source financial facts and documented formulas.
- Incomplete inputs and assumptions are disclosed.
- Forecasts are reproducible and never presented as guaranteed outcomes.
- Performance, tenant isolation and audit tests pass.

### Phase 7 — AI Financial Intelligence

**Purpose:** Add evidence-grounded conversational assistance and insights over authorised, validated financial information.

**Scope**
- AI orchestration, conversation lifecycle and insight generation.
- Permission-aware retrieval of workspace data and approved calculation outputs.
- Evidence references, provenance, confidence/uncertainty and user controls.
- AI-assisted classification and explanation with human review where required.

**Required contracts before implementation**
- AI permission scopes and consent/withdrawal semantics.
- Evidence object/reference and citation requirements.
- Retrieval authorization and workspace boundary enforcement.
- Prompt/data retention, redaction and provider data-handling policy.
- Tool/action allowlist and prohibition on trade execution or financial-record mutation without approved workflows.
- Evaluation datasets, hallucination/grounding tests and safety criteria.

**Exit criteria**
- Every material financial claim is grounded in authorised evidence or clearly labelled as unavailable/assumption.
- Cross-workspace access tests fail closed.
- AI cannot execute trades or transfer money.
- Permission revocation and data deletion are enforced.
- Quality, safety and regression evaluations pass.

### Cross-cutting production-readiness gate

Before production launch for any relevant service, close and verify:
- Authentication, authorization, tenant isolation, secrets, encryption and key rotation.
- Data retention, export, deletion, legal hold and backup expiry.
- RPO/RTO, restore drills and disaster recovery.
- Observability, alert thresholds, incident response and audit access.
- Load, resilience, dependency failure and security testing.
- Deployment, rollback, migration compatibility and operational runbooks.
- Regulatory/legal review for external financial-data integrations, including Account Aggregator eligibility/partner model before direct FIU integration.

## 5. Contract readiness checklist (per capability)

A capability is **contract-ready** only when all applicable items are reviewed and version-controlled:

- [ ] Purpose, scope, actors and user journeys.
- [ ] Owning service and explicit data ownership.
- [ ] API paths, methods, schemas, errors, auth and idempotency.
- [ ] Database tables, constraints, indexes, migration order and rollback strategy.
- [ ] Events, versioned schemas, producer/consumer ownership and compatibility policy.
- [ ] Financial semantics, precision, rounding and provenance (where applicable).
- [ ] Security, authorization, workspace isolation and audit.
- [ ] Retry, timeout, failure and reconciliation behaviour.
- [ ] Retention, deletion and operational requirements applicable to the phase.
- [ ] Acceptance criteria and unit/contract/integration/E2E test cases.
- [ ] Dependencies and backward-compatibility impact.

Not every capability uses every item; explicitly mark non-applicable items with rationale.

## 6. Pull request and change governance

Every implementation PR must:
1. Link the relevant blueprint section, ADR and approved contract.
2. State the capability and phase.
3. List APIs, DB migrations, events and data changes.
4. Include tests for success, validation, authorization, failure and idempotency as applicable.
5. Demonstrate workspace isolation for workspace-scoped resources.
6. Update contracts/docs and `docs/CHAT-HANDOFF.md` when behaviour or project state changes.
7. Report commands actually run and exact results; never claim unexecuted checks.
8. Avoid unrelated refactors and scope expansion.

A contract change PR must explain:
- Why the existing contract is insufficient.
- Producer/consumer and stored-data impact.
- Backward compatibility and migration/rollout plan.
- Security and financial-semantic impact.
- Required approval before implementation.

## 7. Current status and immediate next actions

Current verified position after PR #4 merge (4 December 2026):
- GitHub `master` contains architecture and contract documentation plus validation workflows.
- WP-04 event envelope/OpenAPI/schema validation is present.
- No production frontend, backend services, production migrations, RabbitMQ topology or live registration/provisioning flow exists.
- The Library blueprint remains v1.1 while GitHub `master` has v1.2; reconciliation remains outstanding.

Recommended next sequence:
1. Reconcile the canonical Library blueprint with GitHub v1.2; keep GitHub master as the verified working baseline until then.
2. Complete Phase 0 exit criteria: approve the Phase 1 build/repository/CI conventions and explicitly decide whether to lock the candidate technology matrix.
3. Prepare the Phase 1 foundation implementation scope and acceptance checklist; begin implementation only after its entry gate is approved.
4. Finalise WP-04 detailed API/security/database contracts and frontend UX designs in parallel with Phase 1.
5. Start Phase 2 Identity/Workspace implementation only after Phase 1 is accepted and both Phase 2 readiness gates are approved.

## 8. Explicit non-decisions

This plan does not:
- Change the approved technology baseline without explicit impact review and product-owner approval.
- Select a cloud provider or production object-storage vendor.
- Set production retention, RPO/RTO, alert thresholds or token TTL.
- Approve direct Account Aggregator/FIU integration.
- Change service boundaries, product scope, financial semantics or approved WP-04 event lifecycle.
- Author production SQL migrations or implement application services.

These decisions remain governed by the blueprint, ADRs and explicit product-owner approval.


## 9. Mandatory backend and frontend readiness gates — 4 December 2026

The product owner approved the following governance rule for the MVP rollout. It applies phase by phase; it does not require completing every future phase's contracts or designs before any implementation can begin.

### 9.1 Backend contract gate

Before backend implementation begins for a phase/capability, the applicable backend contracts must be completed, reviewed and approved:

- OpenAPI/API definitions: endpoints, methods, request/response schemas, validation, error model, pagination and idempotency.
- Database contracts: service-owned tables, columns, types, constraints, indexes, relationships, migration order and rollback/compatibility approach.
- Domain ownership and service boundaries.
- Events and inter-service integration contracts, where applicable.
- Authentication, authorization, workspace isolation and audit requirements.
- Transaction boundaries, concurrency, retries, failure/reconciliation behaviour and data lifecycle.
- Acceptance criteria and contract/integration/security test expectations.

No backend implementation may invent or silently assume an unresolved API, schema, event or domain rule.

### 9.2 Frontend design gate

Before frontend implementation begins for a phase/capability, the applicable UI/UX design package must be completed, reviewed and approved:

- Page layouts, navigation and user journeys.
- Wireframes and high-fidelity screen designs.
- Component specifications and reusable interaction patterns.
- Responsive layouts and behaviour for supported viewport sizes.
- Design tokens, colour palette, typography, spacing, styling and theming.
- Form validation, loading, empty, error, success, disabled and permission-denied states.
- Accessibility and interaction behaviour.
- Screen-level acceptance criteria.

No frontend implementation may invent or silently change an unapproved page flow, visual system or interaction behaviour.

### 9.3 Incremental Agile execution

- Gates apply to the phase/capability entering implementation, not to the entire product roadmap at once.
- Future-phase API/database contracts and UI/UX designs may be prepared in parallel with current-phase implementation.
- Once both applicable gates are approved, backend and frontend implementation may proceed incrementally and in parallel against the agreed contracts and designs.
- Deliver vertical slices; integrate and test continuously; demonstrate the working capability and obtain phase acceptance before progressing.
- Platform-only foundation work may proceed where its own scope, technology choices, build conventions, infrastructure and acceptance criteria are approved. It must not implement business workflows whose gates remain open.

### 9.4 Change control

Agile iteration is permitted, but approved contracts and designs are controlled baselines. A proposed change must document its rationale and impact on APIs, database/migrations, events, UI/UX, security/privacy, financial semantics, compatibility, tests and downstream phases. Obtain the required product-owner approval, update the source artefacts and tests, then implement. No silent scope or architecture changes.

### 9.5 Phase entry checklist

A phase/capability may enter implementation only when:

- [ ] Backend contracts are approved, or explicitly marked not applicable with rationale.
- [ ] Database schemas and migration approach are approved, or explicitly marked not applicable with rationale.
- [ ] Frontend UI/UX designs are approved, or explicitly marked not applicable with rationale.
- [ ] Design-system/theme requirements and responsive states are approved for frontend scope.
- [ ] Security, financial semantics, dependencies and acceptance criteria are reviewed.
- [ ] Required test strategy and phase exit criteria are agreed.

This governance decision does not change FinSight product scope, architecture, service boundaries, technology choices or phase order.
