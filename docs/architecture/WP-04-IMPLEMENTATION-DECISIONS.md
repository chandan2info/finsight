# WP-04 — Implementation Decisions (Approval Required)

**Status:** Recommendation proposal; none of the decisions below is approved until the product owner confirms it.  
**Parent contract:** `WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`  
**Implementation plan:** `WP-04-IMPLEMENTATION-PLAN.md`

This document resolves the implementation-plan questions into recommended defaults for review. It does not alter the approved event lifecycle or authorize production implementation.

## Decision 1 — Durable Personal workspace provisioning record

**Recommendation: APPROVE a dedicated `personal_workspace_provisioning` table in Workspace DB.**

Why:
- Makes the one-Personal-workspace-per-Identity-user invariant explicit and enforceable.
- Provides an operational state to reconcile delayed or failed event delivery.
- Keeps external Identity user IDs as references, without cross-service foreign keys.
- Separates provisioning workflow state from the long-lived workspace aggregate.

Proposed constraints:
- Unique `identity_user_id`.
- Unique `provisioning_id`.
- Unique `workspace_id`.
- `workspace_id` and `owner_membership_id` reference Workspace-owned records only.
- Provisioning row, workspace, OWNER membership, inbox completion and both outbox events commit in one Workspace DB transaction.

Suggested statuses: `IN_PROGRESS`, `PROVISIONED`. The row should normally be created and completed within the same transaction; `IN_PROGRESS` is useful only if the implementation later needs a separately committed claim. Do not introduce a long-lived intermediate state without a demonstrated need.

## Decision 2 — RabbitMQ topology, retries and dead-lettering

**Recommendation: durable topic exchanges, one queue per consumer, manual acknowledgements, publisher confirms, and consumer-specific retry/DLQ paths.**

Proposed routes:
- `identity.events` → `identity.user-email-verified.v1` → Workspace provisioning queue.
- `workspace.events` → `workspace.workspace-created.v1` → Account queue and Analytics queue.
- `workspace.events` → `workspace.personal-workspace-provisioned.v1` → Identity activation queue.

Recommended baseline:
- Durable topic exchanges and durable queues.
- Persistent messages and publisher confirms.
- Manual acknowledgements only after the consumer's local transaction commits.
- One independent queue per consumer; Account/Analytics delivery must not block Identity activation.
- Quorum queues for critical workflow queues, subject to local resource and operational validation.
- Dead-letter queue per consumer, with alerting and audited redrive.
- Separate retry queues with TTL/dead-letter routing, not immediate hot-loop requeue.
- Keep event identity and correlation ID unchanged on redrive.

**Proposed retry schedule (approval required):** 5 delayed retries at approximately 5 seconds, 30 seconds, 2 minutes, 10 minutes and 30 minutes, then DLQ. Retry only transient infrastructure failures. Invalid schema, unsupported event version, untrusted producer, unknown user and conflicting provisioning identity should be quarantined immediately.

Rationale: bounded recovery without indefinite message churn. These timings are an initial operational proposal, not an SLO; tune them against the expected registration experience and alerting/support coverage.

**Operational acceptance:** prove publisher-confirm handling, consumer crash windows, duplicate delivery, retry routing, DLQ visibility, redrive and no message loss in integration tests against the pinned RabbitMQ version before production.

## Decision 3 — Setup-pending status API

**Recommendation: APPROVE a minimal setup-status endpoint, using a scoped opaque continuation token.**

Proposed endpoint:
- `GET /api/v1/auth/setup-status`

Proposed behaviour:
- Successful email verification may return a high-entropy, short-lived opaque setup-continuation token.
- Store only its hash server-side; bind it to the user and provisioning workflow.
- It is not an access token or refresh token and cannot access workspace or financial resources.
- Endpoint accepts the token through a secure mechanism and returns only `PENDING_SETUP` or `READY` plus a conservative retry hint.
- It must not accept email address as a lookup key.
- Generic invalid/expired responses, strict rate limits, short expiry, no-store caching, no secrets in logs.
- Once ready, user proceeds through the normal login flow; normal tokens are still issued only after Identity has committed `ACTIVE`.

**Proposed polling policy:** start at 2 seconds, increase to 5 seconds, then 10 seconds; stop after 2 minutes and show a “setup is taking longer” message with a safe retry path. The exact schedule and token lifetime require approval and security review.

Rationale: avoids making a user guess whether setup completed while preserving the invariant that setup-pending users receive no authenticated application session.

## Decision 4 — Initial Personal workspace name, country and currency

**Recommendation: collect country and preferred base currency explicitly during registration or a short post-verification setup step; do not infer currency from IP address.**

Proposed India-first defaults:
- Country default: `IN`, visibly editable.
- Base currency default: `INR`, visibly editable.
- Workspace display name default: `Personal`, editable later in Workspace settings.
- Persist the selected country and currency on the Workspace record.
- Validate currency against the supported ISO 4217 set and country against the supported ISO country set.
- Never use the workspace base currency to overwrite an individual account's actual currency.

If registration is intentionally kept minimal, collect country/currency in the post-verification setup step before Workspace provisioning. The event should carry only the fields required by Workspace to provision; do not put email or financial data in it.

**Decision required:** whether the product wants country/currency in registration or in the post-verification setup step. The India defaults above are recommendations, not assumptions to hard-code.

## Decision 5 — Shared event envelope and schema validation

**Recommendation: define a versioned shared JSON Schema for the common envelope before implementation.**

Required envelope fields remain those in the approved contract:
- `eventId`, `eventType`, `eventVersion`, `occurredAt`, `producer`, `correlationId`, `aggregateId`, `payload`.

Recommendations:
- Store payload schemas separately as currently done.
- Validate the envelope and payload at producer/consumer boundaries.
- Enable UUID and RFC 3339 date-time format assertions in schema validation.
- Treat event type/version as immutable contract identity.
- Use backward-compatible additive payload evolution within a version; breaking changes require a new event version.
- Keep broker headers/routing metadata separate from domain payload.

This is a required technical contract for reliable implementation; exact registry tooling can remain deferred while the schema and compatibility rules are version-controlled.

## Decision 6 — Proposed implementation order

After approval:
1. Freeze the shared envelope schema and event compatibility rules.
2. Finalise Workspace and Identity DB logical schemas and Flyway migrations.
3. Finalise Identity/Workspace OpenAPI contracts, including verification response and setup-status endpoint.
4. Implement service-local inbox/outbox persistence and dispatcher/consumer infrastructure.
5. Implement Identity verification producer and Workspace provisioning consumer.
6. Implement Workspace completion producer and Identity activation consumer.
7. Add RabbitMQ topology, retry/DLQ/redrive and operational metrics.
8. Run contract, integration, failure-injection, security and end-to-end tests.

## Approval record

No decision is approved by the existence of this document. Record explicit product-owner approval for each decision before updating the canonical blueprint or treating these values as implementation requirements.
