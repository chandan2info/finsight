# WP-04 — Identity and Workspace Database Contracts

**Status:** Detailed logical database contract and migration specification proposal  
**Date:** 4 December 2026  
**Parent:** `WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`  
**Implementation plan:** `WP-04-IMPLEMENTATION-PLAN.md`  
**Scope:** Identity verification, post-verification setup, Personal workspace provisioning, inbox/outbox persistence and activation acknowledgement.

This document defines the logical schema, constraints, indexes, transaction boundaries and migration sequence required for WP-04. It is a contract proposal, not executable Flyway SQL and not evidence that either service database or its tables currently exists. Final SQL must be generated against the verified service baseline and tested against the pinned PostgreSQL version.

## 1. Non-negotiable database boundaries

- Identity Service owns `identity_db`; Workspace Service owns `workspace_db`.
- Each service uses its own database credentials and Flyway history.
- A shared PostgreSQL cluster is acceptable, but the services must not share a database owner credential or access each other's database.
- Cross-service IDs are opaque external references. Never create cross-database foreign keys, SQL joins, triggers or database-level cascades.
- UUID primary keys; `timestamptz` timestamps stored in UTC; `jsonb` for event envelopes/payloads; optimistic `version` columns for mutable aggregates.
- Secrets are never stored in plaintext. Verification and continuation secrets are represented only by cryptographic hashes.
- Monetary values are not stored in these WP-04 tables. Workspace `base_currency` is an ISO 4217 code and does not change financial-account currency.
- Use database constraints for uniqueness and referential integrity; application checks alone are insufficient.

## 2. Identity database logical schema

Database: `identity_db`  
Migration ownership: Identity Service only.

### 2.1 `users` — Identity aggregate additions

The existing Identity user table remains the owner of identity and activation state. WP-04 requires these fields to exist (add them if absent):

| Column | PostgreSQL type | Nullability / constraint | Meaning |
|---|---|---|---|
| `id` | `uuid` | PK | Identity user ID |
| `email` | `varchar(320)` | NOT NULL; unique under the approved email-normalisation policy | Login identifier |
| `password_hash` | `varchar(255)` | NOT NULL | Password hash only; never raw password |
| `display_name` | `varchar(160)` | NOT NULL | Identity profile display name |
| `status` | `varchar(32)` | NOT NULL; check constraint | `PENDING_VERIFICATION`, `PENDING_SETUP`, `ACTIVE`, and any already-approved terminal/disabled states |
| `email_verified_at` | `timestamptz` | NULL until verified | Successful email verification time |
| `workspace_provisioning_status` | `varchar(32)` | NOT NULL; default `NOT_REQUESTED`; check constraint | `NOT_REQUESTED`, `REQUESTED`, `PROVISIONED` |
| `provisioning_id` | `uuid` | NULL until email verification; unique when non-null | Stable identity for the one Personal provisioning workflow |
| `workspace_id` | `uuid` | NULL until completion | External Workspace ID; deliberately no FK |
| `owner_membership_id` | `uuid` | NULL until completion | External Workspace membership ID; deliberately no FK |
| `setup_country_code` | `char(2)` | NULL until setup submission | Selected ISO 3166-1 alpha-2 country code |
| `setup_base_currency` | `char(3)` | NULL until setup submission | Selected supported ISO 4217 base currency |
| `setup_workspace_display_name` | `varchar(100)` | NULL until setup submission | User-selected workspace name; default `Personal` |
| `version` | `bigint` | NOT NULL; default 0 | Optimistic-lock version |
| `created_at`, `updated_at` | `timestamptz` | NOT NULL | UTC audit timestamps |

Constraints and rules:
- `provisioning_id` is unique when populated; use a partial unique index if nullable.
- `workspace_id` and `owner_membership_id` are external references, not foreign keys.
- A user may be `PENDING_SETUP` with `workspace_provisioning_status=NOT_REQUESTED` while the post-verification setup form is awaiting submission.
- After setup submission, the state remains `PENDING_SETUP` and provisioning status becomes `REQUESTED`.
- Only consuming a valid `PersonalWorkspaceProvisioned.v1` event changes provisioning status to `PROVISIONED` and user status to `ACTIVE` in one Identity DB transaction.
- The three setup fields must be all absent before setup submission or all present after it. Enforce with a table check constraint.
- The database can validate country/currency shape; the application must validate membership in supported ISO code sets.

### 2.2 `email_verification_tokens`

| Column | Type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK |
| `user_id` | `uuid` | NOT NULL FK → `users.id` |
| `token_hash` | `varchar(128)` | NOT NULL, unique; hash of high-entropy token |
| `expires_at` | `timestamptz` | NOT NULL |
| `consumed_at` | `timestamptz` | NULL until single-use consumption |
| `created_at` | `timestamptz` | NOT NULL |
| `created_ip_hash` | `varchar(128)` | NULL; optional privacy-reviewed abuse signal |

Rules:
- Never persist or log the raw verification token.
- Consume exactly once using a row lock or conditional update (`consumed_at IS NULL AND expires_at > now()`).
- Multiple outstanding challenges and resend invalidation policy must follow the approved Identity security contract; do not infer a policy here.
- Add an index on `(user_id, created_at DESC)` for challenge lookup and lifecycle operations.

### 2.3 `setup_continuation_tokens`

| Column | Type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK |
| `user_id` | `uuid` | NOT NULL FK → `users.id` |
| `provisioning_id` | `uuid` | NOT NULL; must match the user's current provisioning workflow |
| `token_hash` | `varchar(128)` | NOT NULL, unique |
| `expires_at` | `timestamptz` | NOT NULL; TTL supplied by security configuration, not hardcoded here |
| `revoked_at` | `timestamptz` | NULL |
| `last_used_at` | `timestamptz` | NULL |
| `created_at` | `timestamptz` | NOT NULL |

Rules:
- Token is high-entropy and opaque; store only a one-way cryptographic hash.
- Bind it to both `user_id` and `provisioning_id`; it is not an access/refresh token and grants no workspace/financial access.
- Keep it valid for setup submission and status polling until expiry/revocation. Do not consume it on first status read. Do not revoke it immediately when provisioning completes: the client must be able to observe `READY` through the status endpoint, subject to the approved TTL and security policy.
- Never log token material. Return generic invalid/expired responses and rate-limit reads/submissions.
- Exact TTL and whether token rotation is required remain security-contract decisions.

### 2.4 `outbox_events`

| Column | Type | Constraint / meaning |
|---|---|---|
| `event_id` | `uuid` | PK; stable event identity |
| `aggregate_type` | `varchar(80)` | NOT NULL |
| `aggregate_id` | `uuid` | NOT NULL; Identity user ID for this producer |
| `event_type` | `varchar(160)` | NOT NULL; e.g. `UserEmailVerified.v1` |
| `event_version` | `integer` | NOT NULL, > 0 |
| `producer` | `varchar(100)` | NOT NULL; authenticated service identifier |
| `correlation_id` | `uuid` | NOT NULL |
| `envelope` | `jsonb` | NOT NULL; immutable shared event envelope |
| `occurred_at` | `timestamptz` | NOT NULL |
| `created_at` | `timestamptz` | NOT NULL |
| `published_at` | `timestamptz` | NULL until publisher confirm |
| `publish_attempts` | `integer` | NOT NULL default 0; >= 0 |
| `next_attempt_at` | `timestamptz` | NULL or scheduled retry time |
| `lease_owner` | `varchar(120)` | NULL; dispatcher claim identity |
| `lease_until` | `timestamptz` | NULL; bounded dispatcher lease |
| `last_error_code` | `varchar(100)` | NULL; sanitised code only, no secret/raw exception |

Indexes:
- Unique PK on `event_id`.
- Partial dispatch index on `(next_attempt_at, created_at)` where `published_at IS NULL`.
- Index on `(aggregate_type, aggregate_id, created_at)` for workflow diagnostics.

Rules:
- Insert the event in the same transaction as the state transition it represents.
- Dispatcher claims rows using a concurrency-safe lease or `FOR UPDATE SKIP LOCKED`; publish with publisher confirms; set `published_at` only after confirm.
- A crash after broker publish but before `published_at` may duplicate delivery; consumers must be idempotent.
- Keep the full immutable envelope so audited redrive preserves `eventId` and `correlationId`. Retention is an operational decision still open.

### 2.5 `inbox_events`

| Column | Type | Constraint / meaning |
|---|---|---|
| `event_id` | `uuid` | PK; deduplication key |
| `event_type` | `varchar(160)` | NOT NULL |
| `event_version` | `integer` | NOT NULL, > 0 |
| `producer` | `varchar(100)` | NOT NULL; verified producer identity |
| `correlation_id` | `uuid` | NOT NULL |
| `envelope` | `jsonb` | NOT NULL; original envelope for audit/replay |
| `received_at` | `timestamptz` | NOT NULL |
| `processed_at` | `timestamptz` | NULL |
| `status` | `varchar(20)` | NOT NULL; `RECEIVED`, `PROCESSED`, `QUARANTINED` |
| `failure_code` | `varchar(100)` | NULL; sanitised code only |

Rules:
- Unique `event_id` prevents duplicate processing.
- Inbox row, domain state change and any resulting outbox events commit in one local DB transaction.
- Acknowledge the broker only after commit.
- Invalid schema, unsupported version, untrusted producer, unknown user and conflicting provisioning identity are quarantined immediately; transient infrastructure errors use the approved retry schedule.
- Retention and payload minimisation must be defined in the data-retention/security policy.

### 2.6 Existing `user_sessions` and `login_audit`

The blueprint already defines these Identity responsibilities. WP-04 does not redefine their full schemas. Login and refresh-token issuance must check `users.status = ACTIVE`; session records must not be created for `PENDING_VERIFICATION` or `PENDING_SETUP`. Do not store access/refresh tokens in the event envelope or audit logs.

## 3. Workspace database logical schema

Database: `workspace_db`  
Migration ownership: Workspace Service only.

### 3.1 `workspaces`

| Column | PostgreSQL type | Nullability / constraint | Meaning |
|---|---|---|---|
| `id` | `uuid` | PK | Workspace ID |
| `name` | `varchar(100)` | NOT NULL | Workspace display name |
| `workspace_type` | `varchar(20)` | NOT NULL; check | `PERSONAL` for this workflow |
| `base_currency` | `char(3)` | NOT NULL | Selected supported ISO 4217 code |
| `country_code` | `char(2)` | NOT NULL | Selected ISO 3166-1 alpha-2 code |
| `status` | `varchar(20)` | NOT NULL; check | Existing Workspace lifecycle; initial row is active only when transaction commits |
| `created_at`, `updated_at` | `timestamptz` | NOT NULL | UTC timestamps |
| `version` | `bigint` | NOT NULL default 0 | Optimistic locking |

Workspace creation must use the values in `UserEmailVerified.v1`; do not infer country/currency from IP. The base currency is a workspace presentation/reporting preference, not a command to rewrite account currencies.

### 3.2 `workspace_memberships`

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK |
| `workspace_id` | `uuid` | NOT NULL FK → `workspaces.id` |
| `user_id` | `uuid` | NOT NULL external Identity user reference; no FK |
| `role` | `varchar(30)` | NOT NULL; `OWNER` for initial provisioning |
| `status` | `varchar(20)` | NOT NULL; approved membership lifecycle |
| `created_at`, `updated_at` | `timestamptz` | NOT NULL |
| `version` | `bigint` | NOT NULL default 0 |

Constraints:
- Unique `(workspace_id, user_id)`.
- Local FK to Workspace only.
- No Identity DB FK and no cross-service lookup during the Workspace transaction.

### 3.3 `personal_workspace_provisioning` — approved dedicated workflow record

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK |
| `identity_user_id` | `uuid` | NOT NULL UNIQUE; external Identity user ID |
| `provisioning_id` | `uuid` | NOT NULL UNIQUE; stable workflow ID |
| `workspace_id` | `uuid` | NOT NULL UNIQUE FK → `workspaces.id` |
| `owner_membership_id` | `uuid` | NOT NULL UNIQUE FK → `workspace_memberships.id` |
| `status` | `varchar(20)` | NOT NULL; `PROVISIONED` for committed initial flow |
| `created_at` | `timestamptz` | NOT NULL |
| `completed_at` | `timestamptz` | NOT NULL for committed `PROVISIONED` row |
| `version` | `bigint` | NOT NULL default 0 |

The approved design requires the provisioning record, workspace, OWNER membership, inbox completion and both outgoing outbox events to commit in one Workspace DB transaction. Do not persist a long-lived `IN_PROGRESS` row in a separate transaction unless a later measured need and approved design justify it. The uniqueness of `identity_user_id` enforces one initial Personal workspace per Identity user; `provisioning_id` and `workspace_id` are independently unique.

### 3.4 Workspace `outbox_events` and `inbox_events`

Use the same logical columns, constraints and dispatch/deduplication semantics as Identity §2.4–2.5, but create and migrate independent Workspace-owned tables. The Workspace outbox stores `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1`; the Workspace inbox consumes `UserEmailVerified.v1`. Do not create shared cross-service outbox/inbox tables.

Indexes:
- Outbox partial dispatch index on unpublished rows.
- Inbox primary key on `event_id`.
- Provisioning unique constraints listed above.
- Membership unique index on `(workspace_id, user_id)`.

## 4. Transaction and state transition matrix

| Workflow step | Identity DB transaction | Workspace DB transaction | Event |
|---|---|---|---|
| Registration | Insert user as `PENDING_VERIFICATION`; create verification challenge | None | No Workspace provisioning event |
| Email verification | Consume one valid challenge; set `email_verified_at`; change user to `PENDING_SETUP`; create stable `provisioning_id`; issue continuation proof record | None | No `UserEmailVerified.v1` yet |
| Setup submission | Validate continuation proof and setup values; persist all setup fields; set provisioning status `REQUESTED`; insert outbox event | None | `UserEmailVerified.v1` |
| Workspace consumes event | None | Inbox + workspace + OWNER membership + provisioning record + both outbox events all commit atomically | `WorkspaceCreated.v1`, `PersonalWorkspaceProvisioned.v1` |
| Identity consumes completion | Inbox + external workspace references + provisioning status `PROVISIONED` + user `ACTIVE` commit atomically | None | Completion consumed |

Important:
- Email verification and setup submission are separate transactions.
- The continuation proof is not an authenticated session.
- Identity must remain non-active until the completion inbox transaction commits.
- No distributed transaction spans Identity and Workspace.

## 5. Migration specification

The repository currently contains documentation contracts, not verified service database baselines or Flyway migration histories. Therefore these are ordered migration specifications, not executable migration files. Before writing SQL, inspect the actual Identity and Workspace service modules, current entity mappings, Flyway locations, naming conventions and deployed schema state. Never run a baseline migration against a populated database without schema inspection and a backup/rollback plan.

### 5.1 Identity migration sequence

| Proposed migration | Purpose | Required verification |
|---|---|---|
| `V__identity_wp04_user_provisioning_fields` | Add missing user verification/provisioning/setup fields; add status/check/partial unique constraints and indexes | Existing rows backfill to a safe explicit state; no user is incorrectly marked verified or active |
| `V__identity_wp04_verification_tokens` | Create `email_verification_tokens` if not already present; hash uniqueness and user FK | Expiry/consumption and concurrent-use tests |
| `V__identity_wp04_setup_continuation_tokens` | Create continuation-token hash table and indexes | Hash-only persistence, user/workflow binding, expiry/revocation |
| `V__identity_wp04_outbox_events` | Create Identity-owned outbox and dispatch indexes | Atomic state+outbox integration test; concurrent dispatcher claim test |
| `V__identity_wp04_inbox_events` | Create Identity-owned inbox and deduplication key | Duplicate completion event and transaction rollback tests |

Use the project's established Flyway version prefix/sequence; the labels above are descriptive names, not literal version numbers. Each migration must be forward-only and independently reviewed. Avoid destructive column changes or dropping legacy auth data.

### 5.2 Workspace migration sequence

| Proposed migration | Purpose | Required verification |
|---|---|---|
| `V__workspace_wp04_workspace_fields` | Ensure workspace name/type/base currency/country/status/version and timestamps exist | Existing workspaces remain valid; supported code validation is application-tested |
| `V__workspace_wp04_memberships` | Ensure membership role/status/timestamps/version and unique `(workspace_id,user_id)` | Existing duplicate membership rows detected and reconciled before unique constraint |
| `V__workspace_wp04_personal_provisioning` | Create dedicated provisioning table with unique external user, workflow ID and workspace ID; local FKs only | Concurrent duplicate provisioning attempts result in one workspace/membership |
| `V__workspace_wp04_outbox_events` | Create Workspace-owned outbox and dispatch indexes | Both events inserted in same transaction as domain records |
| `V__workspace_wp04_inbox_events` | Create Workspace-owned inbox with unique event ID | Redelivery and rollback tests |

Use the project's established Flyway version prefix/sequence. The sequence is logical: if the current service schema already contains a table or column, migration must be additive and idempotent in the project's Flyway convention, not duplicate it.

### 5.3 Required migration test matrix

- Fresh database migration from empty state.
- Upgrade from the latest supported pre-WP-04 schema.
- Flyway validation and checksum stability.
- PostgreSQL constraint tests for every unique/check/FK constraint.
- No cross-database FK or database credential.
- Existing users/workspaces preserved; no implicit activation or workspace creation.
- Partial unique index behaviour for nullable Identity provisioning IDs.
- Workspace duplicate membership/provisioning prevention under concurrent transactions.
- Rollback of forced failures leaves no partial workspace, membership, provisioning row, inbox completion or outbox event.
- Re-run application startup against already-migrated schema without schema drift.

## 6. Decisions intentionally not fixed by this contract

The following remain open and must not be silently assigned values:
- Exact setup-continuation token TTL and any rotation policy.
- Retention/archival/deletion periods for verification challenges, continuation tokens, inbox and outbox envelopes.
- Supported ISO country/currency allowlists and workspace display-name character policy.
- Existing user email normalisation/case-folding policy.
- Existing status enums and how legacy disabled/locked users map to the WP-04 state machine.
- Exact Flyway version numbers and baseline migration strategy until service repositories and live schema are inspected.
- Outbox lease duration, batch size, polling interval, retry storage and alert thresholds.
- Whether quarantined event envelopes are retained in the inbox or copied to a restricted quarantine store; retention/security policy must decide.
- Exact database role/permission grants and backup/RPO/RTO configuration.

## 7. Acceptance criteria

1. Identity and Workspace databases are independently owned and migrated.
2. No cross-service SQL access, credentials or foreign keys exist.
3. Email verification only moves Identity to `PENDING_SETUP`; it does not enqueue Workspace provisioning.
4. Setup submission persists the selected country/currency/name and enqueues exactly one `UserEmailVerified.v1` event atomically.
5. Verification and continuation token material is stored only as hashes.
6. Workspace's one-Personal-workspace-per-Identity-user invariant is enforced by database uniqueness.
7. Workspace, OWNER membership, provisioning row, inbox completion and both outbox events commit in one local transaction.
8. Identity activates the user only when the valid completion event and activation update commit in one Identity transaction.
9. Duplicate events and concurrent retries cannot create duplicate workspaces or memberships.
10. Migration tests prove fresh install, upgrade safety, constraints, transaction rollback and no cross-service references.

## 8. Implementation boundary

This document is a detailed database contract and migration specification only. It does not add executable Flyway SQL, alter a running database, or implement Identity/Workspace services. SQL migrations may be authored only after the current service code and schema baseline have been inspected and the migration plan reviewed.
