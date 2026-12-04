# WP-04 — Identity–Workspace Implementation Plan (Proposal)

**Status:** Proposed implementation design; not yet approved for production implementation  
**Parent contract:** `docs/architecture/WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`  
**Scope:** First-time Personal workspace provisioning after mandatory email verification

This document translates the approved event lifecycle into an implementation plan. It does not change the approved event semantics. Items marked **Decision required** must be explicitly approved before they become implementation contracts.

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
5. Insert one `UserEmailVerified.v1` outbox record with a stable `provisioningId`.
6. Commit before returning the verification-started response.

Transaction B — provisioning acknowledgement:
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

The following are logical table contracts, not final SQL migrations. Use UUID primary keys, UTC timestamps, explicit status columns, optimistic versioning where mutable aggregates require it, and service-local foreign keys only.

### Identity database

| Table | Proposed purpose and important fields |
|---|---|
| `users` | Existing identity aggregate; add/confirm `status`, `email_verified_at`, `workspace_provisioning_status`, `provisioning_id`, `workspace_id`, `owner_membership_id`, `version`. Workspace IDs are external references, not FKs. |
| `email_verification_tokens` | `id`, `user_id` FK, `token_hash` unique, `expires_at`, `consumed_at`, `created_at`. Never persist raw tokens. |
| `outbox_events` | `event_id` unique, `aggregate_type`, `aggregate_id`, `event_type`, `event_version`, `correlation_id`, `payload`, `occurred_at`, `created_at`, `published_at`, `publish_attempts`, `last_error`. |
| `inbox_events` | `event_id` unique, `event_type`, `producer`, `correlation_id`, `received_at`, `processed_at`, `status`, `failure_code`. Persist only the minimum payload needed for audit/replay policy. |
| `login_audit` | Existing security audit responsibility; record activation and rejected login outcomes without secrets. |

### Workspace database

| Table | Proposed purpose and important fields |
|---|---|
| `workspaces` | `id`, `name`, `workspace_type`, `base_currency`, `country_code`, `status`, `created_at`, `version`. |
| `workspace_memberships` | `id`, `workspace_id` FK, external `user_id`, `role`, `status`, `created_at`; unique `(workspace_id, user_id)`. |
| `personal_workspace_provisioning` | `id`, external `user_id` unique, `provisioning_id` unique, `workspace_id` unique, `owner_membership_id`, `status`, `created_at`, `completed_at`. This makes the one-Personal-workspace-per-Identity-user invariant explicit. |
| `outbox_events` | Same logical event-delivery fields as Identity, owned and migrated by Workspace. |
| `inbox_events` | Same logical deduplication/processing fields as Identity, owned and migrated by Workspace. |

**Constraints to prove in migration tests**
- One initial Personal workspace per external Identity `user_id` (unique business key).
- One membership per `(workspace_id, user_id)`.
- One provisioning workflow per external Identity user and per `provisioning_id`.
- Unique `event_id` in each service inbox and outbox.
- Workspace/membership/provisioning records and the two outgoing events commit atomically.
- No cross-database foreign keys or SQL access.

**Decision required:** confirm whether `personal_workspace_provisioning` is a durable domain record or whether the unique external-user key on `workspaces` is sufficient. The explicit record is recommended because it gives operators a queryable workflow state and supports reconciliation.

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

**Decision required:** approve queue type, exchange names, routing-key naming, retry queue strategy, DLQ retention and alert thresholds. Do not deploy broker topology until these are pinned.

## 4. Retry and outbox dispatch proposal

- Outbox dispatcher claims unpublished rows safely across replicas (for example, row locking with `SKIP LOCKED`), publishes with confirms, then records successful publication.
- A dispatcher crash after broker publish but before marking the row published may publish again; consumers must therefore remain idempotent.
- Consumer acknowledges only after inbox/domain/outbox transaction commit.
- Retry only transient infrastructure failures. Invalid schema, unknown producer, conflicting identity and unsupported event version are quarantined rather than endlessly retried.
- Use bounded exponential backoff with jitter and per-consumer DLQ.
- Redrive retains original `eventId` and `correlationId`; operators must not edit event identity or payload in place.
- Alert on oldest unpublished outbox age, queue depth/age, retry rate, DLQ arrivals and users stuck in `PENDING_SETUP`.

**Decision required:** numerical retry attempts, delay schedule/ceiling, outbox retention, DLQ retention and alert thresholds. These depend on operational SLOs and should not be guessed.

## 5. Setup-pending user experience and API

The approved contract permits a safe setup-status endpoint but does not require one.

Proposed minimal read contract:
- `GET /api/v1/auth/setup-status`
- Authenticated by a short-lived, narrowly scoped setup-continuation proof issued after successful email verification; it is not an access/refresh token and grants no workspace data access.
- Response contains only a generic state such as `PENDING_SETUP` or `READY`, plus a retry hint; no workspace IDs or internal event details.
- Strict rate limits, short expiry, no email enumeration, no financial/workspace resource access.
- Once provisioning completes, the client proceeds to the normal login flow; tokens are still issued only by the normal login endpoint for an `ACTIVE` user.

**Decision required:** whether to expose this endpoint, whether to use a scoped continuation proof or a one-time setup-status reference, and the polling interval/maximum duration. Do not expose an unauthenticated lookup by email address.

## 6. Workspace defaults and registration data

The event payloads intentionally do not contain email address or financial data. Workspace creation still needs a name, country and base currency.

**Decision required before API/schema finalisation:**
- Which display name to use for the initial Personal workspace (for example, a user-provided label versus a neutral default).
- Whether country and base currency are collected at registration or in a post-verification setup step.
- Whether INR is merely the India-first default or an explicit user selection.
- Behaviour when country/currency are missing or changed later.

Do not hard-code these defaults in the Workspace consumer until the product decision is recorded.

## 7. Contract and test plan

### Schema and contract tests
- Parse all three JSON Schema documents using a Draft 2020-12 validator.
- Enable format assertions for UUID and date-time in the validator configuration.
- Positive fixtures for each event payload.
- Negative fixtures: missing required field, extra field, invalid UUID, invalid timestamp, wrong workspace type.
- Validate the shared envelope separately once its schema is approved.
- Verify producer/consumer event name, version, payload and routing-key compatibility.

### Identity tests
- Registration creates `PENDING_VERIFICATION` and no workspace event.
- Valid verification atomically consumes token, changes state and writes exactly one outbox event.
- Invalid/expired/reused token does not start provisioning.
- Outbox dispatcher retries and safely republishes after crash windows.
- Identity remains `PENDING_SETUP` until completion inbox transaction commits.
- Duplicate completion event is a no-op.
- Unknown user, wrong provisioning ID, wrong workspace ID/type and untrusted producer never activate.
- Login/refresh/token issuance denied until `ACTIVE`.

### Workspace tests
- Valid verification event creates one Personal workspace and OWNER membership.
- Duplicate event ID and duplicate provisioning ID do not create duplicates.
- Different event IDs for the same user/provisioning workflow still resolve to the same workspace and membership.
- Workspace and both outgoing outbox events are atomic under forced failures.
- Account/Analytics event delivery failure does not block Identity completion delivery.

### Cross-service integration tests
- End-to-end registration → verification → workspace creation → completion acknowledgement → activation.
- Broker redelivery at each boundary.
- Consumer crash before commit and after commit/before ack.
- Outbox publish/mark-published crash window.
- Retry exhaustion, DLQ alert and redrive.
- Workspace DB unavailable and Identity DB unavailable.
- Reconciliation of stuck `PENDING_SETUP`.
- Verify no cross-service DB credentials, queries or foreign keys.

## 8. Implementation sequence

1. Approve the decision-required items in Sections 2–6.
2. Freeze the shared event envelope and payload compatibility policy.
3. Finalise Identity and Workspace OpenAPI contracts, including verification response and optional setup status.
4. Finalise per-service migrations and uniqueness constraints.
5. Implement outbox/inbox infrastructure in each service with contract tests.
6. Implement Identity verification producer and Workspace provisioning consumer.
7. Implement Workspace event producers and Identity completion consumer.
8. Add RabbitMQ topology, retry/DLQ, redrive and operational alerts.
9. Add end-to-end integration, failure-injection and security tests.
10. Update the blueprint, ADRs and chat handoff with approved decisions and verified results.

## 9. Explicit non-goals

- No production implementation in this proposal.
- No cross-service database access or distributed SQL transaction.
- No login/token issuance while Identity is `PENDING_VERIFICATION` or `PENDING_SETUP`.
- No automatic deletion of a successfully created workspace solely because acknowledgement delivery is delayed.
- No account/financial data access as part of setup-pending state.
- No assumption that Account/Analytics consumers must complete before Identity activation.
