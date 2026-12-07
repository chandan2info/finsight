# FinSight — Chat Handoff and Continuity Guide

**Purpose:** Preserve project continuity when a ChatGPT conversation becomes long, reaches its context limit, or work is continued in a new chat.

## 1. Start here in every new chat

Before doing FinSight work:

1. Open the GitHub repository: https://github.com/chandan2info/finsight
2. Read `docs/architecture/FinSight_Product_Architecture_Blueprint.md` in full.
3. Read this file: `docs/CHAT-HANDOFF.md`.
4. Read `docs/architecture/STAGE-0-STATUS.md`.
5. Inspect the latest commits, branch, working tree (if local tools are available), and any open pull requests/issues.
6. Check whether the user has provided newer decisions or work notes in the current conversation.
7. Summarise the current state and proposed next task before making changes.

The **complete architecture blueprint in this repository** is the project source of truth mirrored from the approved Library master. If the Library master is newer, reconcile it first and update the repository mirror. Do not assume a summary or old chat transcript supersedes the blueprint.

## 2. Copy-and-paste prompt for a new chat

Use this prompt when continuing FinSight in a new ChatGPT conversation:

> Continue my FinSight project from the existing GitHub repository:
> https://github.com/chandan2info/finsight
>
> First read these files completely:
> - `docs/architecture/FinSight_Product_Architecture_Blueprint.md`
> - `docs/CHAT-HANDOFF.md`
> - `docs/architecture/STAGE-0-STATUS.md`
>
> Treat the architecture blueprint as the mandatory source of truth. Inspect the latest GitHub state and recent commits before proposing or changing anything. Also check the current ChatGPT Library master blueprint if accessible and reconcile any version difference.
>
> Do not guess what was completed in the previous chat. Verify files, commits, tests, and actual implementation state. Continue from the documented next steps. Do not change scope, service boundaries, financial semantics, APIs, events, database ownership, or technology decisions without explaining the impact and obtaining my approval. Update the handoff document and relevant project documentation whenever a material decision or implementation milestone changes.
>
> Start by reporting: current branch and latest commit, verified implementation status, open decisions, test/build status, and the single best next task. Do not start coding until the relevant blueprint and contracts have been reviewed.

## 3. Project identity and direction

- Project name: **FinSight** (working/project name; public brand not final).
- Product: Complete Financial Intelligence Platform, not merely an expense or portfolio tracker.
- Market: India first, expandable globally.
- Initial users: salaried professionals and active investors.
- Product model: multi-user SaaS with workspace isolation.
- Personal workspace first; Family and Business workspaces are future expansions.
- Initial financial categories: bank accounts, credit cards, mutual funds, stocks and ETFs.
- Advanced investment analytics, financial planning and AI are part of the intended initial complete product for supported categories; do not defer them merely because other asset categories are phased.

## 4. Approved architecture and engineering direction

- Frontend: Angular.
- Backend: Java / Spring Boot microservices.
- Build: Maven (approved build system).
- Database: PostgreSQL, with service-owned databases and credentials.
- Messaging: RabbitMQ 4.x as the initial broker candidate.
- API contracts: OpenAPI 3.
- Deployment: managed Docker; Kubernetes is not required initially.
- Local infrastructure: Docker Compose.
- Object storage: private S3-compatible storage abstraction.
- Observability: OpenTelemetry-based.
- Repository: monorepo, independently buildable and deployable services.
- No direct cross-service database access.
- Versioned events, outbox/inbox, idempotent consumers, retries and dead-letter handling.
- Financial calculations must be deterministic, reproducible, versioned and evidence-backed.
- Use BigDecimal/decimal arithmetic for monetary values; never binary floating point for money.

WP-03's isolated compatibility slice has passed its recorded CI checks; production security, resilience, load, observability and deployment validation remain open. Do not overstate the spike as production certification.

## 5. Important approved domain and security decisions

### Financial semantics

- Bank debit to broker is a transfer/funding event, not a stock purchase.
- Credit-card purchase is an expense; card bill payment is settlement, not a second expense.
- Investment contributions are investments, not household consumption.
- Unrealised gains are not cash income.
- Dividends are income; reinvested dividends must not be double-counted.
- Refunds and reversals should link to original transactions.
- Preserve source/import provenance for every financial record.
- Reconciliation: closing balance = opening balance + credits − debits.
- Net worth = assets − liabilities.
- XIRR uses dated investor cash flows, with validated numerical solving and explicit missing-history disclosure.
- Track calculation version, input-data version, valuation date and data completeness.

### Identity and workspace provisioning

- Email verification is mandatory before login.
- Registration creates a `PENDING_VERIFICATION` user.
- Successful email verification changes the user to `PENDING_SETUP`; the user then submits country, preferred base currency and workspace display name in a post-verification setup step. Identity publishes `UserEmailVerified.v1` only after setup details are validated and persisted.
- Workspace Service provisions a Personal workspace and OWNER membership.
- User becomes `ACTIVE` only after successful workspace provisioning.
- No access or refresh token before email verification and successful provisioning.
- Verification tokens are secure, single-use, expiring, stored as hashes; proposed expiry is 24 hours.
- Generic registration/resend responses should avoid email enumeration.
- Approved WP-04 completion contract: Workspace publishes `PersonalWorkspaceProvisioned.v1` through its transactional outbox; Identity consumes it through its inbox and activates only after the completion event is committed.
- `UserRegistered.v1` is not the provisioning trigger; `UserEmailVerified.v1` is.
- Contract: `docs/architecture/WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`; payload schemas: `contracts/events/identity-workspace-provisioning/`.
- All six WP-04 implementation decisions were explicitly approved on 4 December 2026. See `docs/architecture/WP-04-IMPLEMENTATION-DECISIONS.md` and `docs/architecture/WP-04-IMPLEMENTATION-PLAN.md`.
- Approved: dedicated Workspace `personal_workspace_provisioning` record; RabbitMQ durable topic exchanges, per-consumer queues, publisher confirms/manual ack, consumer-specific retry/DLQ; retries at ~5s, 30s, 2m, 10m, 30m then DLQ; setup-status endpoint with hashed opaque continuation token and 2s/5s/10s polling capped at 2m; post-verification setup collects country/currency with editable `IN`/`INR` defaults and `Personal` workspace name; the `UserEmailVerified.v1` payload carries `countryCode`, `baseCurrency` and `workspaceDisplayName`; shared versioned event envelope JSON Schema with producer/consumer validation and UUID/date-time format assertions.
- Still open as implementation configuration/contracts: exact continuation-token TTL, DLQ/outbox retention, alert thresholds, RabbitMQ quorum queue resource sizing, detailed OpenAPI/DB schemas and migrations, and executable contract/integration/security tests.

### Authentication

- Short-lived JWT access tokens; proposed lifetime 10 minutes.
- Rotating opaque refresh tokens in Secure, HttpOnly cookies.
- Proposed refresh lifetime: 7 days idle, 30 days absolute.
- Asymmetric signing with key ID and key rotation.
- Refresh token hashes stored server-side; token-family reuse detection.
- SameSite=Lax, Secure, HttpOnly; narrow cookie path and CSRF validation for cookie-authenticated state-changing operations.
- Access token held in Angular memory only, not localStorage.
- Refresh reuse revokes the affected session family.
- Logout revokes refresh session; already issued JWT expires naturally, with revocation checks for sensitive operations.

### Workspace isolation

- Workspace owns financial accounts and data, not an individual login.
- Every protected operation validates user identity, workspace membership, permission and resource ownership.
- A client-supplied workspace ID is context, never proof of authorisation.
- No cross-service SQL or database joins.

## 6. Current verified repository state

Repository: https://github.com/chandan2info/finsight

- Default branch observed: `master`.
- Repository was initially empty.
- Initial documentation commits were published through the connected GitHub integration.
- Full approved blueprint v1.2 is published to `docs/architecture/FinSight_Product_Architecture_Blueprint.md` on `master` (merged 4 December 2026). The ChatGPT Library copy was last verified as v1.1 and remains unsynchronised; treat merged GitHub `master` as the current working baseline until the exact Library copy is reconciled.
- Latest verified commit at the time this handoff file was created: `05d716a56fd8a2ec2d424fca8999b29867c87923` (full blueprint v1.1); subsequent WP-03 documentation commits are newer. Always inspect the live branch head.
- A separate Stage 0 status file exists at `docs/architecture/STAGE-0-STATUS.md`.
- This handoff guide is being added as `docs/CHAT-HANDOFF.md`.

**Important:** Re-check the repository's latest commit before relying on the SHA above. Subsequent documentation commits will change it.

The repository is currently a planning/documentation baseline. No application microservices, frontend implementation, production database, cloud infrastructure or financial data integrations should be assumed to exist.

## 7. Stage 0 open gates / next work

**WP-03 maturity comparison — 4 December 2026:** The original spike identified an unpublished Angular version and a Flyway migration auto-configuration gap. The candidate matrix is revised to Spring Boot 4.1.3 / Spring Cloud 2025.1.2 / Gateway 5.0.2, Angular 22.2.7 / TypeScript 6.0.3, PostgreSQL 17.12, RabbitMQ 4.4, Java 25, Node 24.15 and Maven 3.10.2. This is a selective maturity strategy, not a blanket downgrade. See `docs/architecture/TECHNOLOGY-COMPATIBILITY-VALIDATION.md` and Blueprint §24.5.1. CI run 47300369620 passed all four jobs: backend integration; Angular install/build and Playwright; Testcontainers 2.0.5 PostgreSQL; and OpenTelemetry 1.68.0 OTLP export. `package-lock.json` was committed as `df9a2ec8cd9bccc782a7c06b7752e2e9b804b3ce`, and `npm ci` passed. The final workflow uses read-only permissions and `npm ci` from the committed lockfile. All four jobs passed in PR run 47300642537 on head `fa6433a898dd86b523efcdd73deb531e4bda24ef`.

Proceed in this order unless a newer approved decision changes it:

1. **Complete WP-03 executable validation:** Re-run revised stack in GitHub Actions; prove migration, gateway, RabbitMQ, Angular build and Playwright. `package-lock.json` is committed and `npm ci`, Angular build and Playwright passed in run 47300369620. The final workflow now uses the committed lockfile with read-only permissions; the simplified workflow passed on latest head in PR run 47300642537. Testcontainers 2.0.5 PostgreSQL 17.12 and OpenTelemetry 1.68.0 OTLP export probes also passed in run 47300369620; preserve their separate jobs.
2. **WP-04 implementation:** Follow the six approved decisions and sequence in `docs/architecture/WP-04-IMPLEMENTATION-PLAN.md`; first freeze the shared event envelope, then finalise Identity/Workspace OpenAPI and DB schemas/migrations. Do not start production code until those detailed contracts are reviewed. Verify exact token TTL, retention/alert configuration and RabbitMQ resource sizing before production.
3. **API contracts:** Complete request/response/error schemas and OpenAPI for Identity and Workspace first.
4. **Database contracts:** Finalise per-service schema, indexes, constraints, migrations and migration tests.
5. **Investment methodology:** Detail XIRR solver, cash-flow construction, cost basis, fee/tax treatment, rounding and independent test fixtures.
6. **Security/data lifecycle:** Finalise retention periods, deletion grace period, legal holds, backup expiry, RPO/RTO before production.
7. **AA integration:** Confirm legal/regulatory eligibility and partner model before any direct FIU production integration.

Do not claim the compatibility spike is fully tested until actual GitHub Actions runs pass. Distinguish official-source compatibility evidence from executed build/integration test evidence.

## 8. Mandatory project governance

For every task:

1. Read the relevant blueprint sections and contracts first.
2. Identify impacted capability, domain, service, database, API, event and milestone.
3. Check for conflicts and dependencies.
4. Stop and explain ambiguity or conflict before implementation.
5. Do not silently expand scope or alter architecture.
6. Preserve financial semantics, provenance, workspace isolation and AI permissions.
7. Add appropriate unit, integration, contract, security, tenant-isolation and E2E tests.
8. Update OpenAPI, event schemas, DB docs and ADRs when contracts change.
9. Update the blueprint and decision history after approved decisions.
10. Report exact files/services changed, commits, migrations, APIs/events, tests actually run, results and known gaps.
11. Never claim success without verification.
12. Keep this handoff file current after material work.

## 9. Latest WP-04 documentation update

- User approved Option A: event-driven `PersonalWorkspaceProvisioned.v1` completion.
- Contract documentation and three versioned event payload schemas were added on branch `docs/wp04-identity-workspace-contract`.
- The blueprint was updated to v1.2; Stage 0 status and this handoff now reflect WP-04 documentation approval.
- PR #2 (`docs/wp04-identity-workspace-contract` → `master`) was marked ready and squash-merged on 4 December 2026. Merge commit: `9aa078ffcfdbbf2826e4ba66994d54433cdb052b`.
- Review confirmed the three payload schemas and lifecycle are aligned with the contract. A duplicate `WorkspaceCreated.v1` row in the blueprint event catalogue was removed in a follow-up commit.
- Added `docs/architecture/WP-04-IMPLEMENTATION-DECISIONS.md` and `docs/architecture/WP-04-IMPLEMENTATION-PLAN.md`. Product owner explicitly approved all six recommendations on 4 December 2026. The blueprint and Stage 0 status now record those decisions. PR #3 now includes the shared event envelope. The provisioning event is emitted after post-verification setup submission, not immediately on verification; its payload carries country, base currency and workspace display name. Remaining task: finalise detailed OpenAPI and DB contracts before service implementation.
- No production service code, migrations, broker topology or live workflow has been implemented. The shared envelope schema is now drafted on `docs/wp04-shared-event-envelope` at `contracts/events/common/event-envelope.v1.schema.json`; the WP-04 contract and implementation plan reference it. PR review and executable Draft 2020-12 validation with UUID/date-time format assertions are still pending. Next: validate the schema and complete OpenAPI/DB contracts. The Library blueprint remains stale (v1.1 versus GitHub v1.2); do not overwrite it with a partial copy.

## 10. How to continue when a chat reaches its limit

- Do not rely on the previous chat being available.
- Start a new chat and paste the prompt from Section 2.
- Provide the GitHub repository URL if it is not already in the new chat.
- Ask the assistant to read the three project documents and inspect current GitHub state.
- Continue from the latest verified commit and open gates.
- If work was in progress but not committed, explicitly tell the new chat what was uncommitted and provide the relevant files or patch. Never assume uncommitted work exists in GitHub.
- Before ending a long session, update this document with: completed work, exact commit SHA, tests/results, decisions approved, unresolved questions, and next task.

**Continuity rule:** GitHub documentation and the canonical blueprint carry project decisions across chats. The previous conversation is context, not the source of truth.


## 11. Post-verification setup sequencing clarification — 4 December 2026

The product owner approved the clarified sequence:
- Email verification moves Identity user to `PENDING_SETUP` but does not trigger Workspace provisioning.
- The user submits the post-verification setup form with editable country `IN`, base currency `INR`, and workspace display name `Personal` defaults.
- Identity validates and persists those values and the provisioning workflow, then writes `UserEmailVerified.v1` to its outbox in the same local transaction.
- The event payload includes `countryCode`, `baseCurrency`, and `workspaceDisplayName` in addition to the existing identifiers and verification timestamp.
- Workspace provisions using those explicit values. Workspace base currency never overwrites the currency of an individual financial account.

This is a contract/documentation change only. No application code, API implementation, database migration, or live provisioning flow is claimed.


## 12. WP-04 post-verification setup contract update — 4 December 2026

- Product owner approved the clarified sequence: email verification moves the user to `PENDING_SETUP`; it does not emit the Workspace provisioning event.
- A post-verification setup submission collects country, preferred base currency and workspace display name (editable defaults `IN`, `INR`, `Personal`).
- Identity persists those values and writes `UserEmailVerified.v1` to its outbox atomically. Its payload now requires `countryCode`, `baseCurrency` and `workspaceDisplayName`.
- Workspace provisions using the supplied values. Workspace base currency must never overwrite an individual account's actual currency.
- Added OpenAPI 3.1 proposal: `contracts/openapi/identity-wp04-setup.yaml`, defining `POST /api/v1/auth/verify-email`, `POST /api/v1/auth/setup` and `GET /api/v1/auth/setup-status`. The verification response proposes returning the opaque continuation token; subsequent calls use `X-Setup-Continuation`. Token TTL and delivery security remain open review items.
- PR #3 remains draft and open; do not merge without explicit product-owner approval. Branch: `docs/wp04-shared-event-envelope`. Latest documentation commits include the event sequencing, payload schema, API proposal, implementation plan, blueprint and handoff updates. Verify live PR head before relying on any commit SHA.
- Documentation/API proposal only. No service code, migrations, broker topology, or live flow has been implemented. Executable OpenAPI and JSON Schema contract tests remain a gate.


## 13. WP-04 Identity/Workspace database contract update — 4 December 2026

- Added `docs/architecture/WP-04-DATABASE-CONTRACTS.md` on PR #3 branch. It defines column-level logical schemas for Identity users, verification tokens, setup-continuation tokens, inbox/outbox, Workspace workspaces, memberships and the approved dedicated `personal_workspace_provisioning` table.
- Includes database constraints, indexes, transaction matrix, ordered Identity/Workspace Flyway migration specifications, migration test matrix and explicit unresolved configuration decisions.
- Email verification and post-verification setup are separate Identity transactions. Verification changes state to `PENDING_SETUP` and creates the continuation proof; setup submission persists country/currency/display name and atomically writes `UserEmailVerified.v1`.
- Workspace provisioning, OWNER membership, provisioning row, inbox completion and both outgoing events remain one Workspace DB transaction. Identity activates only after the completion event transaction commits.
- Migration SQL has deliberately not been authored: actual Identity/Workspace service modules and Flyway/schema baselines must be inspected first. No service code or database has been changed.
- PR #3 remains draft/open pending schema/OpenAPI executable validation and review. Do not merge without explicit user approval.


## WP-04 contract validation update — 4 December 2026

- Added `validation/contracts/validate_wp04_contracts.py` and pinned validator dependencies.
- Added `.github/workflows/wp04-contract-validation.yml` to run JSON Schema Draft 2020-12 validation with UUID/date-time format assertions and OpenAPI 3.1 validation.
- The first observed GitHub Actions run (ID `47362434086`) completed successfully: validator installation and the contract-validation step both passed.
- Validation covers all four JSON Schemas, positive and negative event payload fixtures, required/extra properties, UUID/date-time formats, envelope structure, and the semantic invariant that `eventType`'s version suffix equals `eventVersion`.
- The validation test was subsequently strengthened to test UUID/date-time formats across every event payload schema and explicitly reject version mismatch. The latest-head GitHub Actions run (ID `47362643036`, head `b3eb3be52a816e7669876fb2454edde18ed3b9d4`) completed successfully.
- The OpenAPI 3.1 setup contract passed `openapi-spec-validator` in the observed successful run.
- PR #3 remains an open draft and has not been merged. No production service code, executable Flyway migrations, broker topology or live provisioning workflow was added.
- The Library blueprint synchronization issue remains unresolved: GitHub master v1.2 is the working baseline; the Library copy was last verified as v1.1. Do not overwrite it with a partial copy.


## PR #3 contract review follow-up — 4 December 2026

- Rechecked GitHub PR mergeability through the REST API. The earlier `mergeable: false` snapshot was transient/stale; the subsequent API response reported `mergeable: true`. Merge-state can show `unstable` while required checks are still running.
- Latest review corrected literal escaped newline sequences in `WP-04-IMPLEMENTATION-PLAN.md` and fixed duplicated numbering in the lifecycle acceptance criteria.
- Contract review clarified that the setup-continuation token must remain usable for status polling after provisioning so the client can observe `READY`; revocation follows the still-open TTL/security policy.
- PR description validation text must reflect that Draft 2020-12 JSON Schema validation with UUID/date-time format assertions and OpenAPI 3.1 validation are now automated in GitHub Actions.
- PR #3 remains draft and unmerged. Keep it unmerged until the latest head check is green and the user explicitly approves merging.


## 14. Phase-wise development execution plan — 4 December 2026

- Added `docs/architecture/PHASE-WISE-DEVELOPMENT-EXECUTION-PLAN.md` on branch `docs/phase-wise-development-execution-plan`.
- The plan formalises contract-first, phase-wise implementation with parallel contract finalisation. It defines Phase 0 readiness, Phase 1 platform foundation, Identity/Workspace, Account/Import, Transaction Intelligence, Investment/Market Data, Analytics/Planning, AI Intelligence and cross-cutting production-readiness gates.
- The plan is delivery sequencing only. It does not lock candidate technology versions, choose a cloud/object-storage vendor, set unresolved token/retention/RPO/RTO values, approve direct AA/FIU integration, change service boundaries or author production migrations.
- Phase 1 is limited to monorepo/build/frontend foundation, local infrastructure, CI, developer conventions and validated cross-cutting scaffolding. It does not claim Identity/Workspace or other financial workflows are implemented.
- WP-04 detailed API/security/database decisions are to be finalised in parallel with Phase 1; Identity/Workspace production implementation remains gated on approved detailed contracts and inspected Flyway baselines.
- At this point the plan is proposed for review in a PR; it is not yet merged or treated as an approved change to the governing blueprint.
- Library blueprint reconciliation remains outstanding: GitHub `master` v1.2 is the verified working baseline; the Library copy was last verified as v1.1.


## 15. MVP delivery governance decision — 4 December 2026

The product owner approved mandatory phase-wise backend and frontend readiness gates:
- Backend implementation for a phase/capability requires approved API contracts, database schemas/migration approach, applicable event/integration contracts, security/authorization, failure/idempotency behaviour and acceptance/test criteria.
- Frontend implementation for a phase/capability requires approved page layouts, user journeys, wireframes/high-fidelity designs, responsive behaviour, reusable components, design tokens/colour/theme/typography, interaction and all relevant loading/empty/error/success/disabled states.
- These gates apply phase by phase, not to the entire future roadmap. Future-phase contracts and designs may be prepared in parallel with the current phase.
- After both relevant gates are approved, backend and frontend can be implemented incrementally in parallel against those baselines, with continuous integration/testing and phase acceptance.
- Platform foundation work can proceed once its own architecture/build/infrastructure scope and acceptance criteria are approved; it must not implement business workflows whose gates remain open.
- Approved changes require explicit impact analysis and approval; update contracts/designs/tests before implementation. No silent changes to scope, architecture, financial semantics or UX baselines.

See docs/architecture/PHASE-WISE-DEVELOPMENT-EXECUTION-PLAN.md §9 for the detailed gate and checklist.

**Current position before Phase 1 foundation PR (superseded by §17 below):** Architecture and planning baseline established; WP-04 event/schema/OpenAPI validation is present; Phase-wise execution plan is merged. The technology matrix is explicitly approved and locked. Production application code and live business workflows have not started. Phase 0 remains open for Library blueprint reconciliation and approval of Phase 1 build/repository/CI conventions and acceptance criteria.


## 16. Phase-wise plan merge and next readiness work — 4 December 2026

- PR #4 `docs: add phase-wise development execution plan` was squash-merged to `master` on 4 December 2026. Merge commit: `c40e3ea8650f7aba6fdb09b3c0124fa24628853d`.
- The execution plan is approved for execution. Section 9 records the product-owner-approved phase-wise backend contract gate and frontend UI/UX design gate. These apply per phase; future-phase contracts/designs can be prepared in parallel.
- The product owner explicitly approved and locked the candidate technology matrix on 4 December 2026. The recorded compatibility CI slice, including run `47300642537`, passed; broader production-readiness gates remain open.
- Phase 0 remains open. Next: reconcile the Library blueprint with GitHub master v1.2; approve Phase 1 repository/build/CI conventions; use the approved locked technology baseline; then prepare the Phase 1 foundation implementation scope and acceptance checklist.
- Phase 1 foundation implementation is now in progress on `feature/phase-1-platform-foundation` (PR #7). See §17 for verified branch/CI/acceptance status. No production business services, production migrations, live RabbitMQ domain topology or business workflows are claimed.
- In parallel, finalise Phase 2 Identity/Workspace detailed API/database/security contracts and UI/UX designs. Do not begin Phase 2 business implementation until Phase 1 is accepted and both Phase 2 gates are approved.


## 17. Phase 1 foundation implementation status — 4 December 2026

**Active branch:** `feature/phase-1-platform-foundation`  
**Pull request:** [#7 — feat: establish Phase 1 platform foundation](https://github.com/chandan2info/finsight/pull/7) (open, draft; intentionally not merged)  
**Latest inspected head:** `00904ca53ee0e12c9f6df49c7dee98c08693d09a`  
**Master baseline at inspection:** `a8d64b271072d4b3bf85493338d189ad2a07a0d6`

### Verified implementation

- Parent-only Maven build at `backend/pom.xml`; no generic runnable platform runtime and no empty business services.
- Apache Maven Wrapper 3.3.4, Maven 3.10.2 distribution and wrapper JAR SHA-256 checksums.
- Approved Spring Boot 4.1.3 / Spring Cloud 2025.1.2 dependency management and Java 25 compiler release.
- Angular 22.2.7 foundation shell with TypeScript 6.0.3, RxJS 7.8.2 and committed npm lockfile.
- Local PostgreSQL 17.12 and RabbitMQ 4.4.0 Compose definitions, health checks, named volumes and placeholder-only environment configuration.
- Backend naming/module convention and Phase 1 acceptance baseline documented.
- Foundation CI workflow with backend Maven verification, frontend `npm ci`/build/test and repository hygiene.

### Latest observed CI

GitHub Actions run `47372820334` completed successfully on the current PR head:
- Backend: success.
- Frontend install/build/test: success.
- Hygiene: success.

The workflow run does not prove Docker Compose startup/health, clean-host setup, or production readiness. Compose YAML/structure was reviewed, but Docker Engine/Compose were unavailable in the implementation environment. PR #7 has no submitted reviews or inline review threads in the inspected snapshot and remains a draft pending owner acceptance.

### Remaining Phase 1 acceptance evidence

- Clean-checkout reproducibility using documented prerequisites and commands.
- Execute Compose on a host with Docker Engine/Compose and verify PostgreSQL/RabbitMQ readiness, persistence and reset behaviour.
- Complete/document frontend shell and routing acceptance applicable to the approved foundation scope.
- Demonstrate health/readiness, structured logging, correlation ID and validated OpenTelemetry conventions where included.
- Confirm CI keeps the separate WP-04 contract validation workflow green.
- Complete the Phase 1 acceptance checklist and record owner acceptance before Phase 2 implementation.

The backend parent is intentionally parent-only. Independent service-module tests are not applicable until an approved business service module is introduced. Do not create placeholder services to satisfy this checklist.

### Governance corrections

- The Phase 1 repository/build/CI baseline and acceptance checklist are approved, and the technology matrix is locked. The old statement that these approvals are still pending is superseded.
- Phase 0's remaining Library blueprint reconciliation is still open.
- Phase 2 Identity/Workspace production implementation remains gated on final reviewed API/security contracts, inspected database baselines/migration plan, and approved frontend designs.
- Successful email verification moves the Identity user to `PENDING_SETUP`; it does not itself publish `UserEmailVerified.v1`. The event is written only after post-verification setup values are validated/persisted. Preserve the approved WP-04 contract and six decisions.
- Do not merge PR #7, promote it to ready, begin Phase 2 business services, or implement production workflows without satisfying the applicable acceptance/approval gates.

### Next task

Complete the remaining Phase 1 acceptance evidence and reconcile the canonical ChatGPT Library blueprint with GitHub blueprint v1.2. Then obtain explicit Phase 1 acceptance. Only after that, continue Phase 2 contract finalisation and its UI/UX gate; do not start Identity/Workspace production code until both are approved.


## 18. Phase 1 infrastructure CI and Phase 2 gate matrix — 4 December 2026

- Added `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-GATE-MATRIX.md` as a planning/review checklist for the next phase. It does not authorize production implementation.
- Latest Phase 1 foundation CI run `47373997733` passed all four jobs: backend, frontend, hygiene and infrastructure.
- The infrastructure job actually started PostgreSQL and RabbitMQ, verified service readiness, verified named persistent volumes, exercised restart/health recovery, and tore down the stack successfully.
- Latest CI run: https://github.com/chandan2info/finsight/actions/runs/47373997733
- This closes the previously unverified Compose runtime gate in CI. It does not by itself complete or accept Phase 1. Remaining evidence includes clean-checkout reproducibility/documented setup, applicable Angular shell/routing acceptance, runtime health/logging/correlation/OpenTelemetry documentation and validation, contract workflow confirmation, Library blueprint reconciliation, and explicit product-owner Phase 1 acceptance.
- The Phase 2 gate matrix records the API, DB/migration, security/privacy, event/broker operations, frontend UX and E2E acceptance requirements. WP-04's approved lifecycle and six decisions remain unchanged.
- Do not create production Identity/Workspace code, SQL migrations, live broker topology or frontend business journeys until Phase 1 is accepted and all applicable Phase 2 contract and UX gates are approved.
- PR #7 remains open and draft; do not merge or mark ready without explicit approval.


## 19. Phase 1 acceptance evidence review — 4 December 2026

- Re-inspected the actual Angular app, package manifest/lockfile, backend parent POM, README, Compose file and foundation workflow.
- CI run `47374796357` (push) and PR run `47374808623` both passed on head `7d15dc38afe0584c9f8e201049156d5a10aa3ccf`: backend Maven Wrapper verification, frontend `npm ci`/build/test, hygiene and full PostgreSQL/RabbitMQ Compose startup/readiness/volume/restart/teardown checks.
- Added `docs/architecture/PLATFORM-OBSERVABILITY-CONVENTIONS.md` to define future service health/readiness, structured logging, W3C trace context, application correlation and OpenTelemetry conventions. It explicitly distinguishes documented conventions and isolated OTLP compatibility evidence from production runtime instrumentation.
- Updated README with architecture/engineering reference links.
- Updated the Phase 1 baseline with evidence and remaining gaps.
- Minimal Angular Router foundation now implemented: neutral home route, wildcard not-found route and return-home link. No product journeys, authentication screens or workspace provisioning were added. Push CI run `47381691075` passed all four jobs; PR run `47381703840` passed all four jobs after a transient Maven Wrapper checksum failure was retried successfully.
- Runtime health/logging/tracing is deferred until an approved runnable service exists; do not add a generic runtime or placeholder microservices.
- Manual setup on the user's macOS host has not been observed in this session. CI clean-checkout evidence is available but does not replace that local smoke check if required by the owner.
- Library blueprint reconciliation remains open (Library v1.1 versus GitHub v1.2).
- Phase 1 is not accepted yet. Product owner review and explicit acceptance remain required before Phase 2 production implementation.


## 20. Blueprint reconciliation and final Phase 1 CI — 4 December 2026

- Reconciled the GitHub canonical blueprint and ChatGPT Library copy. Both are version 1.2; the Library file was updated from version 4 to version 6 after refreshing metadata and applying an optimistic-version check.
- Corrected the malformed WP-07 / WP-08 boundary in both copies, removed duplicated authentication-policy text, and aligned the approved locked technology baseline and WP-03 compatibility evidence.
- Preserved the WP-04 implementation decisions and post-verification setup/database-contract sections. The repository remains the authoritative engineering source; future changes must be reflected in both copies after explicit product decisions.
- GitHub blueprint reconciliation commit: `c0c769ddc1e97e7d110beb61ea6f4573f297e828`.
- Final push CI run `47376481745` and PR CI run `47376492601` passed all four jobs on that exact head: backend Maven verification; frontend `npm ci`, Angular production build and tests; hygiene; and PostgreSQL/RabbitMQ Compose runtime readiness, named-volume checks, restart recovery and teardown.
- Current branch head at this review: `c0c769ddc1e97e7d110beb61ea6f4573f297e828`.
- PR #7 remains open as a draft, not merged. Phase 1 has not been product-owner accepted. Remaining acceptance item: manual macOS setup evidence if the product owner requires it, plus explicit product-owner acceptance. Runtime health/logging/tracing remains deferred until an approved runnable service exists.


## 21. Minimal Angular route foundation — 4 December 2026

- Product owner approved proceeding with a minimal route shell after the Phase 1 review.
- Added `@angular/router` 22.2.7, root `RouterOutlet`, `APP_ROUTES`, neutral `PlatformHomeComponent` and wildcard `NotFoundPageComponent`.
- Updated frontend tests to assert router bootstrap, home and wildcard routes, and ensure this foundation does not introduce login, registration or workspace provisioning.
- Updated frontend and root README guidance.
- First frontend CI attempt caught an over-strict test regex; corrected the test. On commit `73c20a1c08806afe55f50cccfe45314e86705098`, push run `47381691075` passed all four jobs.
- PR run `47381703840` passed frontend, hygiene and infrastructure. Its first backend attempt hit a Maven Wrapper checksum validation failure; retrying only that failed job succeeded. No backend source/configuration change was made.
- Updated the Phase 1 acceptance baseline and Stage 0 status to mark the minimal routing gate verified. Product journeys remain separately gated.
- Current branch must be rechecked after this documentation update and its CI run. Do not mark Phase 1 accepted or merge PR #7 without explicit product-owner approval.


## 12. Phase 1 acceptance and engineering standards — 4 December 2026

- The product owner explicitly accepted Phase 1 in the conversation on 4 December 2026. Record this as product-owner acceptance; do not imply that Phase 2 contracts, local macOS setup or production readiness have thereby been approved.
- Phase 1 CI evidence remains: run `47373997733` passed backend, frontend, hygiene and Docker Compose infrastructure jobs, including PostgreSQL/RabbitMQ readiness, persistent volumes and restart recovery. Manual setup on the user's macOS host was not performed in this session.
- The active branch remains `feature/phase-1-platform-foundation`; the foundation PR #7 remains open and draft, not merged. Do not merge or mark ready without explicit approval.
- Added `docs/engineering/ENGINEERING-CODING-STANDARDS.md` to define project-wide Java/Spring Boot and Angular coding, package, dependency, documentation, testing and review conventions. The existing `docs/architecture/BACKEND-MODULE-AND-JAVA-NAMING-CONVENTIONS.md` remains authoritative for backend module/package naming and hexagonal layering.
- The product owner approved the engineering coding standard on 4 December 2026. It is now mandatory for new Phase 2 code. It explicitly distinguishes target structure from current implementation: backend remains parent-only; frontend remains a minimal Angular shell with strict TypeScript enabled.
- Root README links the new standard. Phase 2 production implementation remains gated by the Identity/Workspace API, database, security, messaging/operations and UX contracts plus executable test plans. Phase 1 acceptance does not waive those gates.
- Next work: review and approve the engineering standard, then close Phase 2 gates in order. Do not create placeholder services or executable migrations to make the repository appear more complete.


## 13. Phase 2 API contract drafting — 4 December 2026

- Product owner approval of `docs/engineering/ENGINEERING-CODING-STANDARDS.md` is recorded; the standard is mandatory for new Phase 2 code.
- Added proposed OpenAPI 3.1 Identity contract: `contracts/openapi/identity-v1.yaml`. It covers registration, resend verification, email verification, post-verification setup/status, login, refresh, logout and current Identity profile.
- Added proposed OpenAPI 3.1 Workspace contract: `contracts/openapi/workspace-v1.yaml`. It covers authenticated workspace list/detail reads and caller membership context. Initial Personal workspace creation remains event-driven, not a client create endpoint.
- Added `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-API-CONTRACT-REVIEW.md` with service ownership, endpoint inventory, approved lifecycle invariants and unresolved product/security/API decisions.
- Updated `validation/contracts/validate_wp04_contracts.py` to validate the original WP-04 setup proposal and both new OpenAPI documents. Contract validation run `47386315857` passed on head `51a5d82b95ef26cdfc9ab13d645fb6a84f5e7ce2`. The full Platform Foundation CI PR run `47386315902` also passed all four jobs on the same head.
- Updated `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-GATE-MATRIX.md` to reflect draft API contract artifacts and the remaining approval decisions.
- No production service code, database migrations, gateway routes or live endpoints have been implemented.
- Explicitly unresolved: registration/profile fields and email normalization; password policy/hash; verification and setup token TTLs; access/refresh token TTL/claims/key lifecycle; refresh cookie attributes and CSRF; rate limits/abuse controls; error format and idempotency; Workspace permission response, pagination and membership mutation scope; Gateway identity propagation; retention/privacy/audit policy.
- Next: validate OpenAPI CI, review the draft contract decisions with the product owner/security, then finalize logical DB contracts and approved UX designs. Do not create production service modules until all applicable gates are approved.


### Verified CI result for Phase 2 API proposals

- Contract validation: [run 47386315857](https://github.com/chandan2info/finsight/actions/runs/47386315857) — passed; validates the four Draft 2020-12 event schemas/fixtures and all three OpenAPI 3.1 files.
- Platform foundation PR CI: [run 47386315902](https://github.com/chandan2info/finsight/actions/runs/47386315902) — all four jobs passed: backend, frontend, hygiene and Compose infrastructure.
- Push CI: [run 47386310321](https://github.com/chandan2info/finsight/actions/runs/47386310321) — passed.
- All three runs correspond to head `51a5d82b95ef26cdfc9ab13d645fb6a84f5e7ce2`.
- These results validate documents and foundation checks only. They do not approve the proposed APIs, execute business endpoints or certify production security.


## 22. Phase 2 security decision recommendations — 4 December 2026

- Added `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-SECURITY-DECISIONS.md` as a proposed decision pack, not an approval record.
- Covers password policy/hash, email verification and setup continuation, access JWT, asymmetric signing/key rotation, refresh rotation/reuse, cookie/CSRF, rate limiting/enumeration, MFA scope, TLS/CORS/Gateway trust, audit/privacy and threat-test scenarios.
- Recommendations are based on current NIST SP 800-63B-4 and OWASP guidance. All SEC-01–SEC-16 decisions remain open pending explicit product-owner/security review.
- Proposed lifetimes: verification 24h, setup continuation 24h, access token 10m, refresh idle 7d / absolute 30d. Proposed password-only minimum is 15 characters; Argon2id is recommended with OWASP's minimum parameters as a floor, subject to load benchmarking.
- Recommended refresh cookie is `__Host-finsight_refresh` (Secure, HttpOnly, SameSite=Lax, Path=/, no Domain) with a server-bound synchronizer CSRF token and exact Origin validation. This differs from the earlier narrow-path cookie candidate and must not be copied into the OpenAPI contract until approved.
- No production security behavior or API implementation was added. API contract and UX/database/security gates remain open.


- Reference follow-up: corrected the OWASP JWT Cheat Sheet URL in the security decision pack. Latest branch head after this correction: `825ce41c87e9a54275d95af960211d8014443f32`. Platform Foundation CI runs `47387171889` and `47387162811` were still running on the preceding documentation commits when last checked; check the workflow for the latest head before treating CI as green.


## 23. Product-owner approval of Phase 2 security baseline — 4 December 2026

- The product owner explicitly approved SEC-01 through SEC-16 in the conversation on 4 December 2026. Recorded in `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-SECURITY-DECISIONS.md`; the approval is product-owner policy approval, not independent security certification.
- Updated Identity OpenAPI proposal to reflect the approved 15-character password minimum (with support for at least 128 characters), 24-hour verification/setup credentials, 10-minute RS256 access JWT, opaque refresh credential with 7-day idle/30-day absolute expiry, rotation/reuse detection, `__Host-finsight_refresh` cookie and synchronizer-token CSRF.
- Added `GET /api/v1/auth/csrf` for same-origin CSRF bootstrap. Refresh/logout now require `X-CSRF-Token`; cookie attributes are explicitly Secure, HttpOnly, SameSite=Lax, Path=/ and no Domain.
- Workspace OpenAPI now documents the approved RS256/10-minute access-token validation baseline while preserving Workspace Service as authority for membership/authorization.
- API contract review and Phase 2 gate matrix distinguish approved security policy from remaining operational details and outstanding product/service-owner API decisions.
- Remaining operational work includes numeric rate limits, audit retention, deployment Origin/CORS allowlist, refresh concurrency/lost-response recovery, issuer/audience/claims values, key custody/rotation runbooks and independent security review. No production code or migrations have been authorized or created.
- CI validation is required for these schema/document updates; latest branch head before this approval update must not be treated as evidence for the new files.


- Latest contract validation after security approval: [WP-04 Contract Validation run 47388168006](https://github.com/chandan2info/finsight/actions/runs/47388168006) passed on head `bcb55b706522457a8230b0136feac6ccf8236f1e`, validating JSON event schemas and all OpenAPI 3.1 files, including the new Identity CSRF bootstrap operation.
- Platform Foundation CI run `47388037510` passed all four jobs on contract head `27cf1adbf88e7a62418f756c0ea313979eb73502`. Full Platform Foundation CI for the latest head `bcb55b706522457a8230b0136feac6ccf8236f1e` was still running at last check (runs `47388167943` / `47388160794`); do not mark latest head fully green until a run completes.
- Product-owner security approval is recorded; no production implementation is authorized by that approval alone. Remaining API/service-owner, database, messaging operations, frontend UX and independent security/operational gates remain open.


## 24. Phase 2 Identity/Workspace API decision recommendations — 4 December 2026

- Continued API contract review after explicit instruction to proceed. No production service implementation or migration created.
- Deeper inspection found that `workspace-v1.yaml` had an incomplete `WorkspaceDetails` schema (truncated country/currency patterns and missing properties) despite prior OpenAPI validation reporting success. Rebuilding the Workspace OpenAPI document with complete schemas and strengthening contract validation to assert critical component schemas, required fields, ISO code patterns, PERSONAL-only type and list response reference.
- Added API-01–API-13 recommendation pack to the API contract review document: registration fields; email canonicalization; /auth/me shape; workspace response/status; OWNER-only role and server-side authorization; cursor pagination; first-slice membership scope; RFC 9457 errors/status semantics; idempotency scope; repeated registration behavior; refresh concurrency recovery; Gateway + downstream JWT validation; versioning/legacy contract policy.
- These API recommendations are proposals only and require explicit product-owner approval. Security baseline SEC-01–SEC-16 remains approved and unchanged.
- Next approval request: product owner to approve or amend API-01 through API-13, particularly email canonicalization, error format, idempotency, refresh retry recovery and service trust boundaries. Once approved, freeze the OpenAPI documents and then proceed to logical database/migration contracts.


## 25. API-01–API-13 approval and contract correction — 5 December 2026

- Product owner explicitly approved API-01 through API-13 on 5 December 2026. Approval supersedes the earlier pending-decision status. It is not service-owner approval, independent security certification or production implementation authorization.
- Approved choices: registration email/password only; canonical email identity = trim + Unicode NFC + IDNA domain + lowercase full address, preserving display form and no provider-specific dot/plus rewriting; minimal /auth/me; Personal/OWNER-only first workspace slice; cursor pagination default 20/max 100; no membership mutation/invitations/Family/Business in first slice; RFC 9457 Problem Details; idempotency keys for registration/setup with 24-hour fingerprint/outcome replay; generic repeated-registration response; atomic refresh compare-and-rotate with same-family/same-nonce lost-response recovery; Gateway and downstream JWT validation; /api/v1 compatibility policy.
- Exact refresh retry grace duration/storage mechanics remain open for threat review and failure tests. Operational rate thresholds, actual CORS/Origin allowlist, issuer/audience, signing-key custody/rotation, audit retention and independent security review remain open.
- Latest contract validation on previous head 1d609511611d388dad140d80f3b203b9752e466f failed: Workspace OpenAPI referenced components/responses/InvalidRequest, but InvalidRequest was mistakenly defined under components/schemas. Platform Foundation CI passed on that head. Moved the response component into the correct OpenAPI section, adopted RFC 9457 schemas, and added recursive local $ref validation. Contract validation is green on the updated head.
- Next: validate corrected OpenAPI files and CI; obtain Identity/Workspace service-owner review; then finalize logical database/data ownership and migration contracts, broker operational settings, frontend UX/state designs and executable lifecycle/failure/security tests. No production services or migrations yet.


## 26. Approved API contracts and CI verified — 5 December 2026

- Final approved Identity/Workspace API contracts, API decision register, Phase 2 gate matrix and this handoff are committed on head 4c88af44bd884be4c99f1648ce2c841c89c60e03.
- Contract validation run 47442372991 passed on that exact head. The validator now traverses every local JSON Pointer reference and asserts approved API contract invariants. The previously broken Workspace InvalidRequest response reference is corrected.
- Platform Foundation CI run 47442372960 passed all four jobs on the same head: backend, frontend, hygiene and infrastructure. The first backend attempt failed only on the transient Maven Wrapper SHA-256 check; retrying that failed job passed. No wrapper configuration or source change was needed.
- PR #7 remains open and draft, not merged. The PR body records API-01–API-13 approval and the CI evidence.
- Next gated work: Identity/Workspace service-owner review, logical database/data ownership contracts and migration ordering, broker operational decisions, frontend UX/state designs, then executable lifecycle/failure/security acceptance. No production implementation is authorized until all applicable gates are approved.


## 27. Identity/Workspace database contract revision 1.1 — 5 December 2026

- Continued after explicit API-01–API-13 approval. Inspected the canonical blueprint v1.2, WP-04 provisioning contract, existing `WP-04-DATABASE-CONTRACTS.md`, approved Identity/Workspace OpenAPI contracts and Phase 2 gate matrix.
- Found and corrected two important persistence/API mismatches in the proposal: the old `users.email` unique field did not separately preserve display form versus API-02 canonical identity; and `display_name NOT NULL` conflicted with API-01 email/password-only registration. Revision 1.1 now uses `email` display + `email_canonical` unique, and makes display name optional/legacy with no synthetic backfill.
- Added the approved 24-hour verification/setup token lifecycle and resend invalidation; added Identity-owned registration/setup idempotency persistence for API-09; expanded refresh sessions into token-family/token-generation lineage with encrypted same-nonce lost-response recovery proposal for API-11; aligned Workspace first-slice constraints to PERSONAL/OWNER and ACTIVE/SUSPENDED/ARCHIVED.
- Added DB-01–DB-10 product-owner review decisions and migration-safety requirements. Exact refresh grace duration/recovery encryption/key custody, operational retention, email canonicalization implementation pin/collision remediation and supported ISO/name validation remain open.
- No executable SQL, Flyway migrations, service modules, database roles or production endpoints were created. Backend remains parent-only; there are no service Flyway baselines or deployed schemas to inspect. This is a logical contract proposal only.
- Next approval request: product owner to approve or amend DB-01 through DB-10. After approval, obtain service-owner review, then freeze the logical schema and only then author migrations after service modules and their Flyway baseline strategy are created/reviewed.

- Follow-up quality check: restored the full Identity-owned outbox and inbox logical schemas after detecting a section replacement issue, removed a duplicate inbox definition, added the missing verification-token `revoked_at` column and partial uniqueness rule, and tightened refresh-token generation uniqueness/current-token constraints. These remain proposal documentation only.

- Final DB contract detail: the refresh-session family row now owns lifetime/revocation state while `refresh_session_tokens` stores each generation; any future migration from the blueprint's single `user_sessions.refresh_token_hash` must preserve active sessions. Idempotency HMAC key versions must remain available for the full 24-hour replay window.

- CI evidence for the database-contract documentation revision: PR Contract Validation run `47499084142` passed on head `d265800eb677da4b62be5d6d1dd8a14da5ca8626`; Platform Foundation CI run `47499084134` passed backend, frontend, hygiene and infrastructure on the same head. These checks validate repository foundations/contracts, not production database migrations or service behavior.


## 28. WP-04 database contract approved — 5 December 2026

- Product owner explicitly approved DB-01 through DB-10 exactly as proposed in `docs/architecture/WP-04-DATABASE-CONTRACTS.md` revision 1.1.
- Approval is recorded in the database contract and Phase 2 gate matrix. The logical database baseline is approved; it is not service-owner sign-off, production implementation authorization, or evidence of deployed schemas.
- Next required gate: Identity/Workspace service-owner review covering table ownership, local transaction boundaries, constraints/indexes, idempotency concurrency, refresh-token recovery threat model, inbox/outbox processing and retention dependencies.
- Keep unresolved API-11 recovery grace duration, recovery encryption/key custody/rotation, outbox/inbox/quarantine/audit retention, canonicalization library/version and collision remediation, supported ISO allowlists, database roles and backup/RPO/RTO open for the relevant threat/operations reviews.
- No executable SQL, Flyway migrations, production services, database roles or endpoints were created. Backend remains parent-only with no service Flyway baselines.
- PR #7 remains open, draft and unmerged. Do not mark ready or merge without explicit approval.


## 29. WP-04 Identity/Workspace pre-implementation architecture review — 5 December 2026

- Completed a repository-level architecture review of the product-owner-approved API-01–API-13, SEC-01–SEC-16 and DB-01–DB-10 contracts, the WP-04 lifecycle/implementation plan, Workspace API, event topology and observability conventions.
- Confirmed the core microservice boundaries: Identity and Workspace own separate databases; cross-service IDs remain opaque; provisioning uses local transactions and at-least-once events; Identity activates only after committed Workspace completion; no distributed DB transaction is introduced.
- Added `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md` with findings R-01–R-11. P1 items include a complete cross-column Identity state matrix, atomic idempotency transaction semantics, authenticated event producer identity, same-event-ID/different-payload detection, mandatory publisher routing/return handling, durable retry/quarantine semantics, browser refresh single-flight/nonce recovery and post-commit notification delivery. P2 items cover continuation-token workflow binding, membership/provisioning lifecycle semantics and canonicalization/type pinning.
- This is an architecture pre-review against repository contracts, not actual service-owner sign-off, independent security certification or review of running services. The backend remains parent-only; no service modules, database baselines, Flyway histories, executable SQL, broker runtime or production endpoints exist.
- Next: resolve P1 refinements R-01–R-07 and R-10; resolve P2 R-08, R-09 and R-11; obtain actual Identity, Workspace, Notification, messaging/platform, security and data/operations owner sign-offs. Then review the service module/bootstrap and migration strategy before creating executable migrations.
- API-11 grace duration, AEAD/key custody/rotation, operational retention, rate thresholds, actual Origin/CORS allowlist, issuer/audience, supported ISO lists, membership lifecycle, database grants and backup/RPO/RTO remain open; no values were invented.
- PR #7 remains open and draft. No merge or ready-for-review action was taken.


## 30. WP-04 R-01 Identity lifecycle matrix drafted — 5 December 2026

- Started the P1 findings sequentially with R-01. Added `docs/architecture/IDENTITY-LIFECYCLE-STATE-MATRIX.md` defining four normal lifecycle states: PENDING_VERIFICATION; PENDING_SETUP/NOT_REQUESTED; PENDING_SETUP/REQUESTED; ACTIVE/PROVISIONED.
- Defined all-or-none setup tuple, all-or-none Workspace reference pair, stable unique provisioning ID, exhaustive cross-column CHECK predicate design, allowed/forbidden transitions, application/event guards, and positive/negative PostgreSQL test scenarios.
- Explicitly gated existing disabled/terminal status handling on inspection of the actual Identity enum, persistence mapping, database baseline and data. No guessed legacy status names; no catch-all CHECK branch.
- Referenced the matrix from WP-04 database contract §2.1. This remains a logical contract refinement, not executable SQL or proof of deployed service schema.
- R-01 is drafted but not closed: Identity service-owner review, legacy-status mapping, final named constraints and PostgreSQL tests remain pending because the backend is still parent-only and has no Identity service baseline.
- Next: verify contract/foundation CI for these documentation updates, then proceed to R-02 (atomic idempotency transaction semantics) only after the R-01 owner-review boundary is recorded. No production code or migrations created.


## 31. R-01 approved; R-02 atomic idempotency contract drafted — 5 December 2026

- Product owner explicitly approved R-01's four-state Identity lifecycle matrix and logical constraint design. The approval does not waive Identity service-owner inspection of the real legacy status enum/schema/baseline, nor authorize SQL or production code.
- Started R-02 only after recording that approval. Created `docs/architecture/IDENTITY-IDEMPOTENCY-ATOMICITY.md` with the single-transaction protocol for idempotency claim + domain mutation + outbox + safe response.
- Defined PostgreSQL unique-conflict serialization, contender behavior after winner commit/rollback, READ COMMITTED fresh-snapshot lookup, rollback and unknown-commit recovery, HMAC request fingerprints/key rotation, 24-hour expiry handling, REGISTER/SETUP atomic work, and concurrency/failure acceptance tests.
- No separately committed IN_PROGRESS row is proposed; that would require an additional lease/timeout/recovery state machine and approval.
- Updated WP-04 DB contract §2.4 and R-02 pre-review finding. R-02 remains a draft pending product-owner approval and Identity service-owner review; PostgreSQL 17.12 executable tests are not implemented.
- R-01 remains pending Identity service-owner legacy mapping and eventual PostgreSQL constraint/upgrade tests. No service code or migrations created.


## 32. R-02 atomic idempotency design approved — 6 December 2026

- Product owner accepted the recommendation to use one short local Identity DB transaction for idempotency-key claim, domain mutation, related local outbox insert and safe response persistence.
- Clarified explicitly that this is not a global ACID transaction across microservices. FinSight retains Saga/Outbox/Inbox for cross-service consistency, with each service committing its own local transaction; no XA/two-phase commit is introduced.
- Updated `IDENTITY-IDEMPOTENCY-ATOMICITY.md`, WP-04 DB contract, architecture pre-review and gate matrix to record approval.
- R-02 product-owner design approval is complete. Identity service-owner review, PostgreSQL 17.12 concurrency/failure tests, canonical fingerprint implementation and expired-key behavior remain open. No service code or migrations authorized/created.
- Next finding is R-03 (authenticated producer identity for events), to be handled separately after confirming the latest CI results and maintaining the one-finding-at-a-time review sequence.


## 33. R-03 event producer authentication contract drafted — 6 December 2026

- Added `docs/architecture/EVENT-PRODUCER-AUTHENTICATION.md` for RabbitMQ publisher authentication, exchange/routing authorization, queue isolation, topology ownership and consumer validation.
- Key security clarification: standard AMQP deliveries do not expose a cryptographically trustworthy original publisher connection identity to consumers. The JSON envelope `producer` is only an assertion. The initial trust model uses unique per-service broker principals, TLS, broker-enforced exchange + routing-key permissions, protected topology and consumer route/schema/producer consistency checks.
- Exchange write ACL alone is not claimed to enforce routing-key/event-type isolation; topic permissions or an equivalent broker-enforced boundary must be verified. Application principals must not manage topology. End-to-end signatures remain conditional on an untrusted broker/federation or an elevated threat model.
- Updated R-03 in the pre-implementation review and gate matrix. R-03 remains pending product-owner and messaging/security owner review, selection/verification of RabbitMQ permissions/plugins, TLS/credential lifecycle, service-owner consumer validation and negative integration tests.
- No RabbitMQ users, ACLs, TLS config, signatures or runtime consumers were implemented. Next: validate CI and obtain R-03 approval before proceeding to R-04.


## 34. R-03 approved and R-04 inbox event conflict contract drafted — 6 December 2026

- Product owner explicitly approved R-03 authenticated event producer trust model. The contract is `docs/architecture/EVENT-PRODUCER-AUTHENTICATION.md`; broker/messaging/security owner validation, actual RabbitMQ permissions/TLS and negative integration evidence remain open. No runtime broker configuration was implemented.
- Added `docs/architecture/INBOX-EVENT-ID-CONFLICT-DETECTION.md` for R-04. It specifies versioned SHA-256 fingerprints over RFC 8785/JCS-canonicalized immutable event content, distinct handling for same-ID/same-content redelivery versus same-ID/different-content conflict, and a separate `inbox_event_conflicts` table so the original inbox row is never overwritten.
- Updated R-03/R-04 in the pre-implementation review, added fingerprint/conflict columns and rules to the WP-04 DB contract, and updated the Phase 2 gate matrix.
- R-04 is not yet approved. Pending product-owner and Identity/Workspace service-owner review; canonicalization library/version; legacy inbox migration/backfill strategy; PostgreSQL 17.12 concurrency/rollback/quarantine tests; alert and retention policy. No SQL, migrations, consumers or runtime handling were implemented.
- PR #7 remains draft and unmerged. Next step is R-04 review/approval before moving to R-05.


## 35. R-04 approved — remaining Phase 2 Identity/Workspace findings — 6 December 2026

- Product owner explicitly approved R-04 event ID/content conflict detection. Approval is recorded in `INBOX-EVENT-ID-CONFLICT-DETECTION.md`; it uses RFC 8785/JCS canonical immutable content, a versioned SHA-256 fingerprint, and a separate service-owned conflict quarantine table. Service-owner review and PostgreSQL integration evidence remain open.
- Product-owner approvals now recorded for R-01, R-02, R-03 and R-04. These are logical/product decisions, not service-owner sign-off or production implementation authorization.
- Remaining repository pre-review findings: R-05 publisher confirms vs mandatory routing/returns/topology proof; R-06 durable retry/quarantine for malformed messages and ack ordering; R-07 browser multi-tab refresh concurrency/lost-response contract; R-08 setup continuation token binding to current provisioning workflow; R-09 membership lifecycle and Personal workspace lifetime; R-10 durable post-commit notification delivery contract; R-11 canonical email library/Unicode-IDNA profile and final PostgreSQL types.
- Additional non-finding implementation gates remain: Identity/Workspace/Notification/messaging/security/data-operations owner reviews; frontend registration-to-login UX approvals; executable API fixtures; migrations and PostgreSQL tests against actual service baselines; RabbitMQ permissions/routing/retry/DLQ tests; retention, key custody, rate limits, CORS, alerting, backup/restore, independent security review and browser E2E.
- PR #7 remains draft and unmerged. No production service code, Flyway SQL, broker runtime configuration or frontend auth flow has been implemented.


## 36. MVP-first Product/UX design direction — 6 December 2026

- Product owner directed to start with MVP first and align the experience to the approved microservices architecture.
- Added `docs/product/FinSight-MVP-PRODUCT-AND-UX-BLUEPRINT.md`, derived from the authoritative Product Architecture Blueprint v1.2.
- The MVP preserves the approved initial categories (bank accounts, credit cards, mutual funds, stocks/ETFs) and required intelligence capabilities (advanced investment analytics, financial analytics/planning and AI). Manual uploads remain first; Account Aggregator is deferred. P0 microservices are preserved; P1 Notification/AA and P2 Asset & Liability remain sequenced later.
- Clarified that microservices are backend ownership boundaries, not one-screen-per-service. UX is organised by user journeys and frontend feature areas, with Gateway APIs composing authorised service data.
- Defined proposed navigation, service-to-capability map, page inventory, eight end-to-end journeys, Figma page structure, design waves, Angular feature organisation and vertical implementation slices.
- This is a working MVP scope/design proposal derived from approved blueprint, not yet a product-owner-approved design freeze. No Figma file/prototype, UI implementation, backend service, endpoint or migration has been created by this work.
- Next: product owner reviews/approves MVP page inventory and key scope questions; then create the Figma design file and foundations, followed by wave 1 high-fidelity designs and clickable prototype. Continue R-05–R-11 later when relevant to implementation gates, not as an unbounded pre-design exercise.


## 37. Overview approved as default MVP landing page — 6 December 2026

- Product owner approved Overview as the default destination immediately after successful login.
- Overview is the Personal workspace's consolidated home: net worth, cash flow, investment position/performance and evidence-backed insights, with clear period/as-of dates, data coverage/completeness and drill-downs to source areas.
- Missing/stale data must be disclosed. Do not present partial imported data as a complete financial picture. AI insights remain grounded in validated data and permission-scoped.
- Detailed KPI definitions, ordering, default period and empty/partial-data/responsive states remain part of the design review; only the default landing-page decision is approved.
- Updated docs/product/FinSight-MVP-PRODUCT-AND-UX-BLUEPRINT.md.
- Next: create the FinSight MVP Figma Design file, establish foundations and app shell, then design the Overview and first onboarding/accounts/import journey. PR #7 remains draft and unmerged.


## 38. Initial FinSight MVP Figma workspace and Overview concept created — 6 December 2026

- Created the Figma Design file [FinSight — MVP Product & UX](https://www.figma.com/design/HnLiAm3VAV1qnVsmISVT7R).
- The authenticated Figma plan is Starter, which limits a file to three pages and one variable mode. To respect that limit, grouped the conceptual 13-page design structure into three working pages: `00 — Product Map & Foundations`, `01 — Design Foundations & Components`, `02 — MVP Screens`. This is not a product-scope reduction.
- Added 22 provisional Light-theme color/spacing/radius tokens, DM Sans typography and a reusable KPI Card component.
- Created an editable 1440 × 1000 desktop Overview concept: sidebar navigation, period selector, import action, data coverage, four KPI cards, cash-flow chart, portfolio allocation, insights and review queue.
- Visually checked the screen, corrected the cash-flow chart wrapper height and rechecked the composition. The chart is visible in the latest screenshot.
- All dashboard numbers are illustrative sample data. The palette, typography and KPI order remain provisional for review. No responsive screens, full onboarding/import journeys or clickable end-to-end prototype have been completed yet.
- Updated the MVP blueprint with the Figma link and plan-limit note. PR #7 remains draft/unmerged; no product code or backend implementation was started by this design work.


## 39. Product A approved as FinSight MVP direction and scope baseline — 6 December 2026

- Product owner explicitly chose **Product A — All-in-One Personal Finance Tracker** as the MVP. Product B is the later product evolution. This supersedes the earlier broad MVP proposal that included advanced investment analytics, extensive planning/scenarios and AI as first-release requirements.
- Rewrote `docs/product/FinSight-MVP-PRODUCT-AND-UX-BLUEPRINT.md` as a focused Product A scope baseline. The approved microservice architecture remains unchanged; delivery order and product scope are narrowed, not the service architecture.
- P0 baseline: secure identity and one Personal workspace; bank/card account registry; manual CSV/XLSX import with preview, validation, review and provenance; transaction search/correction/categorisation; duplicate/transfer/card-settlement integrity; basic cash flow and net-worth overview; basic MF/stock/ETF holdings tracking; lightweight monthly category budgets; responsive and secure platform quality.
- Deferred: Account Aggregator, PDF/OCR, family/business workspaces, other asset/liability categories, advanced investment analytics, goals/scenarios/retirement planning, AI assistant/decision lab and proactive notifications.
- Recommended import baseline is CSV/XLSX first. PDF/OCR is deferred for reliability and scope control. Mutual funds/stocks/ETFs remain basic tracking only in P0.
- Architecture boundary clarification: the existing top-level approved service inventory does not clearly establish a standalone Import Service. The UX may have an Import Centre, but a new microservice must not be created without a separate architecture decision. Import orchestration ownership must be confirmed against existing service boundaries before implementation.
- Preserved the Neo Aurora brand direction with restrained professional interactions: subtle hover, 150–200 ms transitions, no 3D tilt or excessive glow.
- Updated MVP navigation, screens, user journeys, data-integrity rules, acceptance criteria, delivery slices and Figma design sequence. Existing Figma file and Overview concept remain a starting point; clickable end-to-end flows are not yet complete.
- This is the Product A scope baseline for review, not evidence of implemented services or production functionality. No API contracts, database schemas, migrations, service code or PR merge were created by this update.
- Next: consolidate the existing prototype around this smaller A scope, then design the onboarding → account → import → transaction review → Overview flow before starting additional feature screens.


## 40. Product A activation and first-import clickable prototype — 6 December 2026

- Continued from the Product A scope baseline and existing Figma file; no duplicate Figma file or extra page was created.
- Updated the Overview and Product Map to reflect the tracker MVP: tracked accounts, cash flow, review queue, lightweight budgets and transparent illustrative sample data.
- Completed editable desktop activation screens: sign-up, verify email, post-verification Personal workspace setup, workspace provisioning pending, workspace ready and sign-in.
- Completed the first-data journey screens: add bank account/credit card, CSV/XLSX import preview/validation, transaction review and Overview.
- Added separate empty-data and populated-data Overview states. Sign-in lands on the empty Overview, as approved; its Add data action starts account onboarding. The confirmed import journey ends on the populated Overview.
- Added optional last-four-digits and opening-balance fields to the first-account form. Full bank credentials, passwords and OTPs are never requested.
- Added ten native Figma click-through interactions: sign-up → verify email → Personal workspace setup → provisioning → ready → sign-in → empty Overview → add account → import → transaction review → populated Overview.
- Corrected the journey reference and import-review language. Imported rows are not treated as confirmed merely because upload succeeded; duplicates, transfers and uncategorised rows remain visible for user review. Only confirmed data should update financial summaries.
- The prototype uses illustrative sample data and simulated click-through states. It does not implement authentication, email delivery, provisioning, file upload, parsing, API calls, database writes or financial calculations.
- Existing Figma Starter three-page limit is preserved. Figma file: https://www.figma.com/design/HnLiAm3VAV1qnVsmISVT7R.
- Remaining UX gates: visual/accessibility review, responsive tablet/mobile layouts, transaction list/detail/edit and import-history states, investment holdings and monthly budget screens, and explicit product-owner design approval.
- Next approved work: complete responsive and transaction-review designs, then obtain design approval and freeze the affected API/data contracts. Do not start production financial-domain code or add an Import microservice without the required architecture decision.
- Phase 2 Identity/Workspace implementation remains separately gated by service-owner reviews, R-05–R-11, security/operations evidence, migrations and executable tests. PR #7 remains draft and unmerged.


## 41. Responsive activation and first-import variants — 6 December 2026

- Added nine editable mobile frames (390 × 1100) and nine tablet frames (1024 × 711) to the existing `02 — MVP Screens` page in the existing Figma file. Original desktop frames and the three-page file structure were preserved.
- Responsive coverage: sign-up, verify email, Personal workspace setup, workspace provisioning, workspace ready, sign-in, add account, CSV/XLSX import and transaction review.
- Mobile drafts use a single-column layout, compact gutters and a 350px content lane; desktop-only reassurance panels are hidden. Account selection/form, import checks and review actions are repositioned for a vertical flow.
- Tablet drafts retain the existing content hierarchy in a 1024px canvas through proportional scaling.
- Structural audit: all 18 frames exist at the expected viewport dimensions and retain the editable text-layer counts of their desktop source frames. Desktop originals were not replaced.
- Important limitation: screenshot/visual QA was unavailable during this pass. Text wrapping, table/card treatment, scrolling, touch targets, safe-area insets and primary-action placement still need visual inspection and correction. These are responsive design drafts, not approved implementation specs.
- The responsive duplicates are not yet linked into the prototype; the ten desktop click-through interactions remain intact.
- No production code, API, migration or service implementation was started. No Import microservice was added.
- Next: refine mobile import/review into readable stacked rows or intentional horizontal scrolling; check account form and action placement; create responsive Overview/Accounts/Transactions views; then request product-owner design approval before freezing UI/API/data contracts.
- Phase 2 Identity/Workspace gates remain unchanged. PR #7 remains draft and unmerged.


## 42. Mobile import and transaction-review refinement — 7 December 2026

- Rebuilt the mobile import and review content in the existing Figma mobile frames as editable single-column card layouts. Compressed desktop table columns were replaced with preview/transaction cards that keep date, description, category/status and amount readable in a vertical sequence.
- Import frame: selected file and account context, four sample preview cards, validation/attention summary, integrity copy and Continue to review action. Measured content fits inside the 390 × 1100 frame.
- Review frame: import summary, three instances of a reusable Mobile / Transaction review card component for ready rows, highlighted possible-transfer and uncategorised review cards, integrity guidance and Confirm reviewed transactions action.
- New editable text uses DM Sans. The repeated ordinary transaction card is componentized and reused rather than duplicated as unrelated visual structures.
- Review content extends beyond the 1100px frame; the confirmation action is below the initial viewport and requires scrolling. Sticky/fixed action behaviour has not been established and must be reviewed. No claim of final mobile usability is made.
- Duplicate integrity guidance is present, but a dedicated duplicate-candidate row and explicit resolution controls were not completed. The exact compare/keep-both/mark-duplicate interaction remains open.
- Figma Starter MCP call limits stopped the final targeted layout pass; screenshot-based visual QA was also unavailable. The last attempted duplicate-card insertion failed before creating that card; prior successful mobile card-layout edits remain in place.
- No production code, API, migration, microservice or contract was changed. The responsive Figma screens remain design drafts pending visual review and product-owner approval.
- Next: finish duplicate candidate and resolution affordances, validate review scrolling and confirmation action discoverability, inspect typography/touch targets, then design responsive Overview, Accounts and Transactions. Preserve the API/data implementation gates.
