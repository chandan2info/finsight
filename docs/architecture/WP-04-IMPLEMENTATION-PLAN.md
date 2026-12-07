# WP-04 — Identity–Workspace Implementation Plan

**Status:** Implementation design approved on 4 December 2026; API-01–API-13, SEC-01–SEC-16 and DB-01–DB-10 product-owner approvals recorded; service-owner refinements, migrations and implementation remain gated  
**Parent contract:** `docs/architecture/WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`  
**Scope:** First-time Personal workspace provisioning after mandatory email verification

This document translates the approved event lifecycle and six approved implementation decisions into the implementation plan. The Identity/Workspace logical database baseline and ordered migration specifications are product-owner approved in `docs/architecture/WP-04-DATABASE-CONTRACTS.md`. They are not executable SQL; the service-owner refinements and actual service/Flyway baseline review remain open. See `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md`.

## 1. Service responsibilities and transaction boundaries

### Identity Service

Owns:
- User registration, credentials, email-verification challenges and user activation state.
- The `UserEmailVerified.v1` producer and `PersonalWorkspaceProvisioned.v1` consumer.
- Identity DB inbox/outbox persistence and the external workspace reference recorded against the user.

Transaction A — successful email verification:
1. Lock or version-check the user and verification challenge.
2. Validate challenge hash, expiry, unused status and user binding.
3. Mark the challenge consumed.
4. Transition `PENDING_VERIFICATION` → `PENDING_SETUP`.
5. Commit before returning the verification-success/setup-required response. Do not create a provisioning outbox event in this transaction.

Transaction B — post-verification setup submission and provisioning request:
1. Require the verified user to be in `PENDING_SETUP` and validate the setup-continuation workflow.
2. Validate country and currency against supported ISO code sets and validate the workspace display name.
3. Create or reuse the stable `provisioningId`; reject conflicting repeated submissions.
4. Persist the selected country, preferred base currency and workspace display name and insert one `UserEmailVerified.v1` outbox record in the same Identity DB transaction.
5. Commit before returning the setup-submitted/provisioning-pending response.

Transaction C — provisioning acknowledgement:
1. Insert/claim the event in the Identity inbox using `eventId` as the deduplication key.
2. Validate event type/version, trusted producer, `provisioningId`, user ID and `PERSONAL` workspace type.
3. Require the user to be `PENDING_SETUP`, or already `ACTIVE` with the same provisioning/workspace identity.
4. Record workspace and owner-membership IDs as external references, mark provisioning complete, and activate the user.
5. Mark the inbox record processed in the same transaction.
6. Commit before acknowledging broker delivery.

Unknown users, mismatched provisioning IDs, conflicting workspace IDs, unsupported event versions and invalid producers must be quarantined and must never activate a user.

### Workspace Service

Owns:
- Personal workspace and OWNER membership records.
- The `UserEmailVerified.v1` consumer.
- `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1` producers.
- Workspace DB inbox/outbox persistence.

Single local transaction:
1. Insert/claim the incoming event in the Workspace inbox.
2. Validate producer, event version and payload.
3. Resolve the unique Personal workspace business key for the external Identity user ID.
4. Create the Personal workspace if absent.
5. Create the OWNER membership if absent.
6. Insert `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1` into the Workspace outbox.
7. Mark the inbox record processed and commit.

A redelivery must resolve to the same workspace and membership and must not create a second completion workflow.

## 2. Persistence proposal

The post-verification setup/status API proposal is versioned at `contracts/openapi/identity-wp04-setup.yaml`. It defines `POST /api/v1/auth/verify-email`, `POST /api/v1/auth/setup`, and `GET /api/v1/auth/setup-status`; verification returns an opaque setup-continuation token with the approved 24-hour lifetime and hash-only persistence. Exact browser transport/recovery details and the notification/email delivery integration remain subject to the pre-implementation and security reviews. Polling is 2s, then 5s, then 10s, stopping after 2 minutes.

The following are logical table contracts, not final SQL migrations. Use UUID primary keys, UTC timestamps, explicit status columns, optimistic versioning where mutable aggregates require it, and service-local foreign keys only.

### Identity database

| Table | Proposed purpose and important fields |
|---|---|
| `users` | Existing identity aggregate; add/confirm `status`, `email_verified_at`, `workspace_provisioning_status`, `provisioning_id`, `workspace_id`, `owner_membership_id`, `setup_country_code`, `setup_base_currency`, `setup_workspace_display_name`, `version`. Workspace IDs are external references, not FKs. |
| `email_verification_tokens` | `id`, `user_id` FK, unique `token_hash`, `expires_at`, `consumed_at`, `created_at`. Never persist raw tokens. |
| `setup_continuation_tokens` | `id`, `user_id` FK, `provisioning_id`, unique `token_hash`, `expires_at`, `revoked_at`, `last_used_at`, `created_at`; hash only, bound to user/workflow. |
| `outbox_events` | `event_id` unique, `aggregate_type`, `aggregate_id`, `event_type`, `event_version`, `correlation_id`, `payload`, `occurred_at`, `created_at`, `published_at`, `publish_attempts`, `last_error`. |
| `inbox_events` | `event_id` unique, `event_type`, `producer`, `correlation_id`, `received_at`, `processed_at`, `status`, `failure_code`. Persist only the minimum payload needed for audit/replay policy. |
| `login_audit` | Existing security audit responsibility; record activation and rejected login outcomes without secrets. |

### Workspace database

| Table | Proposed purpose and important fields |
|---|---|
| `workspaces` | `id`, `name`, `workspace_type`, `base_currency`, `country_code`, `status`, `created_at`, `version`. |
| `workspace_memberships` | `id`, `workspace_id` FK, external `user_id`, `role`, `status`, `created_at`; unique `(workspace_id, user_id)`. |
| `personal_workspace_provisioning` | `id`, external `identity_user_id` unique, `provisioning_id` unique, local `workspace_id` and `owner_membership_id` unique/FK, `status`, `created_at`, `completed_at`, `version`. |
| `outbox_events` | Same logical event-delivery fields as Identity, owned and migrated by Workspace. |
| `inbox_events` | Same logical deduplication/processing fields as Identity, owned and migrated by Workspace. |

**Constraints to prove in migration tests**
- One initial Personal workspace per external Identity `user_id` (unique business key).
- One membership per `(workspace_id, user_id)`.
- One provisioning workflow per external Identity user and per `provisioning_id`.
- Unique `event_id` in each service inbox and outbox.
- Workspace/membership/provisioning records and the two outgoing events commit atomically.
- No cross-database foreign keys or SQL access.

**Approved:** create a dedicated `personal_workspace_provisioning` table in Workspace DB. Enforce unique external `identity_user_id`, `provisioning_id`, and `workspace_id`; Workspace-owned IDs may have local foreign keys only. Provisioning, workspace, OWNER membership, inbox completion and both outbox events commit in one Workspace DB transaction.

For complete columns, check constraints, partial/unique indexes, outbox dispatch leases, inbox status semantics and migration order, use the dedicated database contract. Do not create SQL migrations until the actual service modules and Flyway baselines have been inspected.

## 3. RabbitMQ topology proposal

Use RabbitMQ 4.x, consistent with the approved architecture. Keep topology declarative and version-controlled.

Proposed logical routes:
- Identity outbox → `identity.user-email-verified.v1` exchange/routing key → Workspace provisioning queue.
- Workspace outbox → `workspace.workspace-created.v1` exchange/routing key → Account and Analytics queues.
- Workspace outbox → `workspace.personal-workspace-provisioned.v1` exchange/routing key → Identity activation queue.

Each consumer gets its own queue and independent acknowledgement/retry lifecycle. Do not make Account/Analytics delivery a prerequisite for Identity activation.

Recommended baseline:
- Durable exchanges and queues.
- Persistent messages and publisher confirms.
- Manual consumer acknowledgements after local DB commit.
- Quorum queues for durable critical workflow queues, subject to load/cost validation.
- Dead-letter queues per consumer, not one shared DLQ.
- Versioned routing keys and schema validation before domain processing.
- Service-specific credentials and least-privilege configure/write/read permissions.

**Approved topology:** durable topic exchanges `identity.events` and `workspace.events`; versioned routing keys shown above; one independent durable queue per consumer; persistent messages; publisher confirms; manual acknowledgements only after local DB commit; quorum queues for critical workflow queues subject to resource validation; consumer-specific retry queues using TTL/dead-letter routing and consumer-specific DLQs; audited redrive preserving event and correlation IDs. Exact DLQ retention and alert thresholds are operational configuration to be set and tested before production.

## 4. Retry and outbox dispatch proposal

- Outbox dispatcher claims unpublished rows safely across replicas (for example, row locking with `SKIP LOCKED`), publishes with confirms, then records successful publication.
- A dispatcher crash after broker publish but before marking the row published may publish again; consumers must therefore remain idempotent.
- Consumer acknowledges only after inbox/domain/outbox transaction commit.
- Retry only transient infrastructure failures. Invalid schema, unknown producer, conflicting identity and unsupported event version are quarantined rather than endlessly retried.
- Use bounded exponential backoff with jitter and per-consumer DLQ.
- Redrive retains original `eventId` and `correlationId`; operators must not edit event identity or payload in place.
- Alert on oldest unpublished outbox age, queue depth/age, retry rate, DLQ arrivals and users stuck in `PENDING_SETUP`.

**Approved transient retry schedule:** five delayed retries at approximately 5 seconds, 30 seconds, 2 minutes, 10 minutes and 30 minutes, then DLQ. Retry transient infrastructure failures only. Invalid schema, unsupported event version, untrusted producer, unknown user and conflicting provisioning identity are quarantined immediately. Outbox/DLQ retention and alert thresholds remain deployment-level operational settings and must be explicitly configured and tested before production; they are not silently fixed by this approval.

## 5. Setup-pending user experience and API

**Approved:** expose the minimal setup-status endpoint described below.

Proposed minimal read contract:
- `GET /api/v1/auth/setup-status`
- Authenticated by a short-lived, narrowly scoped setup-continuation proof issued after successful email verification; it is not an access/refresh token and grants no workspace data access.
- Response contains only a generic state such as `PENDING_SETUP` or `READY`, plus a retry hint; no workspace IDs or internal event details.
- Strict rate limits, short expiry, no email enumeration, no financial/workspace resource access.
- Once provisioning completes, the client proceeds to the normal login flow; tokens are still issued only by the normal login endpoint for an `ACTIVE` user.

**Approved:** use a high-entropy, short-lived opaque setup-continuation token, store only its hash, bind it to the user and provisioning workflow, and expose no email-based lookup. Poll at 2 seconds, then 5 seconds, then 10 seconds; stop after 2 minutes and show a safe retry path. The exact token TTL is set in the detailed security/API contract and verified before implementation.

## 6. Workspace defaults and registration data

The event payloads intentionally do not contain email address or financial data. Workspace creation still needs a name, country and base currency.

**Approved workspace defaults and collection point:**
- Collect country and preferred base currency in a post-verification setup step, before Workspace provisioning.
- Defaults are country `IN`, base currency `INR`, and workspace display name `Personal`; country/currency are visibly editable.
- Validate country and currency against supported ISO code sets.
- Persist selected country and currency on the Workspace record. A workspace base currency must never overwrite an individual financial account's actual currency.
- Workspace name can be edited later in Workspace settings.
- Do not infer country/currency from IP address.

## 7. Contract and test plan

### Schema and contract tests
- Parse all three JSON Schema documents using a Draft 2020-12 validator.
- Enable format assertions for UUID and date-time in the validator configuration.
- Positive fixtures for each event payload, including `UserEmailVerified.v1` with valid ISO country/currency codes and workspace display name.
- Negative fixtures: missing required field, extra field, invalid UUID, invalid timestamp, wrong workspace type, malformed country/currency codes, blank or oversized workspace display name.
- Validate `contracts/events/common/event-envelope.v1.schema.json` using a Draft 2020-12 validator with UUID and date-time format assertions enabled; validate each event payload against its corresponding versioned payload schema.
- Verify producer/consumer event name, version, payload and routing-key compatibility.

### Identity tests
- Registration creates `PENDING_VERIFICATION` and no workspace event.
- Valid verification consumes the token and changes state to `PENDING_SETUP`; it does not write a provisioning event. Setup submission persists the selected setup values and writes exactly one outbox event atomically.
- Invalid/expired/reused token does not start provisioning.
- Outbox dispatcher retries and safely republishes after crash windows.
- Identity remains `PENDING_SETUP` until completion inbox transaction commits.
- Duplicate completion event is a no-op.
- Unknown user, wrong provisioning ID, wrong workspace ID/type and untrusted producer never activate.
- Login/refresh/token issuance denied until `ACTIVE`.

### Workspace tests
- Valid `UserEmailVerified.v1` event, including country, preferred base currency and workspace display name, creates one Personal workspace and OWNER membership with those selected values.
- Duplicate event ID and duplicate provisioning ID do not create duplicates.
- Different event IDs for the same user/provisioning workflow still resolve to the same workspace and membership.
- Workspace and both outgoing outbox events are atomic under forced failures.
- Account/Analytics event delivery failure does not block Identity completion delivery.

### Cross-service integration tests
- End-to-end registration → email verification → post-verification setup submission → provisioning event → workspace creation → completion acknowledgement → activation.
- Broker redelivery at each boundary.
- Consumer crash before commit and after commit/before ack.
- Outbox publish/mark-published crash window.
- Retry exhaustion, DLQ alert and redrive.
- Workspace DB unavailable and Identity DB unavailable.
- Reconciliation of stuck `PENDING_SETUP`.
- Verify no cross-service DB credentials, queries or foreign keys.

## 8. Implementation sequence

1. Freeze the shared event envelope schema and payload compatibility policy.
2. Finalise Identity and Workspace OpenAPI contracts, including verification response and setup-status endpoint.
3. Finalise per-service logical schemas, Flyway migrations and uniqueness constraints.
4. Implement service-local inbox/outbox persistence and dispatchers with contract tests.
5. Implement Identity verification producer and Workspace provisioning consumer.
6. Implement Workspace event producers and Identity completion consumer.
7. Add declarative RabbitMQ topology, approved retry/DLQ/redrive behaviour and operational metrics.
8. Run contract, integration, failure-injection, security and end-to-end tests, including broker crash windows and stuck-setup reconciliation.
9. Update the blueprint, ADRs and handoff with verified implementation results.

## 9. Explicit non-goals

- No production implementation in this proposal.
- No cross-service database access or distributed SQL transaction.
- No login/token issuance while Identity is `PENDING_VERIFICATION` or `PENDING_SETUP`.
- No automatic deletion of a successfully created workspace solely because acknowledgement delivery is delayed.
- No account/financial data access as part of setup-pending state.
- No assumption that Account/Analytics consumers must complete before Identity activation.


## 5. Pre-implementation review status — 5 December 2026

The product-owner-approved logical database baseline has been reviewed for architecture consistency. Findings and required refinements are recorded in `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md`. This repository review is not service-owner sign-off. Resolve the P1 findings and obtain accountable Identity, Workspace, Notification, messaging/platform, security and data/operations reviews before creating service modules, executable migrations or production endpoints.
