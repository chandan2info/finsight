# WP-04 — Identity and Workspace Database Contracts

**Status:** Product-owner approved logical database contract baseline (DB-01–DB-10 approved 5 December 2026); Identity/Workspace service-owner review pending  
**Revision:** 1.1  
**Date:** 5 December 2026  
**Parent:** `WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md`  
**Implementation plan:** `WP-04-IMPLEMENTATION-PLAN.md`  
**Scope:** Identity verification, post-verification setup, Personal workspace provisioning, inbox/outbox persistence and activation acknowledgement.

This document defines the product-owner-approved logical schema, constraints, indexes, transaction boundaries and migration sequence required for WP-04. It is not executable Flyway SQL and is not evidence that either service database or its tables currently exists. Detailed pre-implementation findings are tracked in `PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md`. Final SQL must be generated against the verified service baseline and tested against the pinned PostgreSQL version.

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

The existing Identity user table remains the owner of identity and activation state. The approved API-02 email policy requires a distinct display value and canonical uniqueness key.

| Column | PostgreSQL type | Nullability / constraint | Meaning |
|---|---|---|---|
| `id` | `uuid` | PK | Identity user ID |
| `email` | `varchar(320)` | NOT NULL | Submitted/display email form after trimming surrounding whitespace; preserve the user's casing and Unicode display form for the Identity profile API |
| `email_canonical` | `varchar(320)` | NOT NULL; UNIQUE | Canonical login and uniqueness key |
| `password_hash` | `varchar(255)` | NOT NULL | Argon2id encoded password hash only; never raw password |
| `display_name` | `varchar(160)` | NULL | Legacy/optional profile field only; not collected or required by API-01 first-slice registration |
| `status` | `varchar(32)` | NOT NULL; check constraint | `PENDING_VERIFICATION`, `PENDING_SETUP`, `ACTIVE`, plus only any pre-existing disabled/terminal states confirmed from the actual baseline |
| `email_verified_at` | `timestamptz` | NULL until verified | Successful email verification time |
| `workspace_provisioning_status` | `varchar(32)` | NOT NULL; default `NOT_REQUESTED`; check constraint | `NOT_REQUESTED`, `REQUESTED`, `PROVISIONED` |
| `provisioning_id` | `uuid` | NULL until email verification; unique when non-null | Stable identity for the one Personal provisioning workflow |
| `workspace_id` | `uuid` | NULL until completion | External Workspace ID; deliberately no FK |
| `owner_membership_id` | `uuid` | NULL until completion | External Workspace membership ID; deliberately no FK |
| `setup_country_code` | `varchar(2)` | NULL until setup submission | Selected ISO 3166-1 alpha-2 country code |
| `setup_base_currency` | `varchar(3)` | NULL until setup submission | Selected supported ISO 4217 base currency |
| `setup_workspace_display_name` | `varchar(100)` | NULL until setup submission | User-selected workspace name; default `Personal` |
| `version` | `bigint` | NOT NULL; default 0 | Optimistic-lock version |
| `created_at`, `updated_at` | `timestamptz` | NOT NULL | UTC audit timestamps |

Constraints and rules:
- `email_canonical` is the unique account identifier. The application computes it by trimming surrounding whitespace, Unicode NFC normalization, IDNA domain conversion and lowercasing the full address. Do not use provider-specific dot or plus-address rewriting.
- Preserve the trimmed submitted/display form separately in `email`, including original casing and Unicode form; API `CurrentIdentity.email` maps to this display value. Authentication and uniqueness lookups use `email_canonical`.
- Do not rely on PostgreSQL `lower()`, `citext`, or a database collation to reproduce the approved Unicode/IDNA canonicalization algorithm. The application and migration backfill must use the same pinned canonicalization implementation.
- Before adding the unique constraint, run a read-only collision report over all existing accounts using the approved canonicalization algorithm. Any collisions stop the migration for explicit remediation; never silently merge accounts or choose a winner.
- Registration accepts only email and password. `display_name` is not a required value in the first slice. If a legacy column exists as NOT NULL, the migration must make it nullable only after confirming no other supported workflow requires it; do not invent placeholder names.
- `provisioning_id` is unique when populated; use a partial unique index if nullable.
- `workspace_id` and `owner_membership_id` are external references, not foreign keys.
- A user may be `PENDING_SETUP` with `workspace_provisioning_status=NOT_REQUESTED` while the post-verification setup form is awaiting submission.
- After setup submission, the state remains `PENDING_SETUP` and provisioning status becomes `REQUESTED`.
- Only consuming a valid `PersonalWorkspaceProvisioned.v1` event changes provisioning status to `PROVISIONED` and user status to `ACTIVE` in one Identity DB transaction.
- The three setup fields must be all absent before setup submission or all present after it. Enforce with a table check constraint.
- The database can validate country/currency shape; the application must validate membership in supported ISO code sets.
- The `ACTIVE` state requires a non-null `email_verified_at`, `workspace_provisioning_status=PROVISIONED`, `workspace_id` and `owner_membership_id`. Exact compatibility with any existing disabled/locked statuses must be established from the real schema before finalising the check constraint.

### 2.1.1 Complete Identity lifecycle cross-column constraints — R-01

The four valid normal lifecycle tuples are defined normatively in `docs/architecture/IDENTITY-LIFECYCLE-STATE-MATRIX.md`. The database must reject every other combination for the three normal statuses:

| `status` | Verification timestamp | Provisioning status | Provisioning ID | Setup country/currency/name | Workspace ID + owner membership ID |
|---|---|---|---|---|---|
| `PENDING_VERIFICATION` | NULL | `NOT_REQUESTED` | NULL | all NULL | both NULL |
| `PENDING_SETUP` — setup not submitted | NOT NULL | `NOT_REQUESTED` | NOT NULL | all NULL | both NULL |
| `PENDING_SETUP` — setup submitted | NOT NULL | `REQUESTED` | NOT NULL | all NOT NULL | both NULL |
| `ACTIVE` | NOT NULL | `PROVISIONED` | NOT NULL | all NOT NULL | both NOT NULL |

Additional requirements:
- The three setup fields are an all-NULL or all-NOT-NULL tuple. When present, enforce uppercase country/currency shape, a non-blank display name and the 100-character maximum; supported ISO membership remains application validation.
- `workspace_id` and `owner_membership_id` are an all-NULL or all-NOT-NULL pair.
- `provisioning_id` is NULL only for `PENDING_VERIFICATION`, is assigned on successful verification, remains stable through the workflow, and is unique when populated.
- The cross-column CHECK must be an exhaustive set of allowed alternatives for `PENDING_VERIFICATION`, `PENDING_SETUP` and `ACTIVE`; do not implement only an ACTIVE minimum check.
- Existing disabled/terminal status values must be discovered from the real Identity baseline and each explicitly mapped to a valid prior lifecycle checkpoint or its own approved invariant branch. No guessed status names and no catch-all CHECK branch are allowed. If a legacy row cannot be mapped unambiguously, migration preflight must stop for remediation.
- CHECK constraints complement, but do not replace, application transition guards and the authenticated Workspace completion-event check required before activation.

The detailed logical predicates, allowed transitions, legacy-status gate and required positive/negative tests are in `IDENTITY-LIFECYCLE-STATE-MATRIX.md`. This is a contract refinement only; it is not executable SQL.

### 2.2 `email_verification_tokens`

| Column | Type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK |
| `user_id` | `uuid` | NOT NULL FK → `users.id` |
| `token_hash` | `bytea` | NOT NULL, UNIQUE; SHA-256 digest of the 256-bit opaque token; check 32 bytes |
| `expires_at` | `timestamptz` | NOT NULL |
| `consumed_at` | `timestamptz` | NULL until single-use consumption |
| `revoked_at` | `timestamptz` | NULL until invalidated by resend or security action |
| `created_at` | `timestamptz` | NOT NULL |
| `created_ip_hash` | `varchar(128)` | NULL; optional privacy-reviewed abuse signal |

Rules:
- Never persist or log the raw verification token.
- Consume exactly once using a row lock or conditional update (`consumed_at IS NULL AND revoked_at IS NULL AND expires_at > now()`). The approved lifetime is 24 hours from issuance.
- The approved resend policy invalidates all prior unconsumed verification challenges before creating the replacement. Enforce at most one unconsumed, unrevoked challenge per user with a partial unique index. A resend for an ACTIVE/ineligible account does not create a challenge or send mail.
- Add an index on `(user_id, created_at DESC)` for challenge lookup and lifecycle operations, plus a partial unique index on `user_id` where `consumed_at IS NULL AND revoked_at IS NULL`.

### 2.3 `setup_continuation_tokens`

| Column | Type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK |
| `user_id` | `uuid` | NOT NULL FK → `users.id` |
| `provisioning_id` | `uuid` | NOT NULL; must match the user's current provisioning workflow |
| `token_hash` | `bytea` | NOT NULL, UNIQUE; SHA-256 digest; check 32 bytes |
| `expires_at` | `timestamptz` | NOT NULL; 24-hour approved lifetime |
| `revoked_at` | `timestamptz` | NULL |
| `last_used_at` | `timestamptz` | NULL |
| `created_at` | `timestamptz` | NOT NULL |

Rules:
- Token is high-entropy and opaque; store only a one-way cryptographic hash.
- Bind it to both `user_id` and `provisioning_id`; it is not an access/refresh token and grants no workspace/financial access.
- Keep it valid for setup submission and status polling until expiry/revocation. Do not consume it on first status read. Do not revoke it immediately when provisioning completes: the client must be able to observe `READY` through the status endpoint, subject to the approved TTL and security policy.
- Enforce at most one active, unrevoked continuation token per `provisioning_id` with a partial unique index; a replacement token revokes the previous row.
- Never log token material. Return generic invalid/expired responses and rate-limit reads/submissions.
- The approved lifetime is 24 hours. Any new issuance revokes the prior active token for that provisioning workflow. Keep the token valid after provisioning completion so the client can observe READY until expiry.

### 2.4 `api_idempotency_records` — registration and setup request replay

This table implements approved API-09 for `POST /api/v1/auth/register` and `POST /api/v1/auth/setup`. It is Identity-owned; it is not a shared cross-service idempotency store.

| Column | PostgreSQL type | Nullability / constraint | Meaning |
|---|---|---|---|
| `id` | `uuid` | PK | Record ID |
| `operation` | `varchar(40)` | NOT NULL | Stable operation scope, e.g. `REGISTER` or `SETUP` |
| `scope_key` | `varchar(100)` | NOT NULL | `REGISTER` anonymous scope or `SETUP:<userId>` |
| `idempotency_key_hash` | `bytea` | NOT NULL; 32-byte SHA-256 digest | Hash of the client-generated high-entropy Idempotency-Key |
| `request_fingerprint` | `bytea` | NOT NULL; 32-byte HMAC-SHA-256 | Fingerprint of the canonical request; key material remains in managed secret storage |
| `fingerprint_key_id` | `varchar(64)` | NOT NULL | Identifier for the HMAC key version used |
| `response_status` | `smallint` | NOT NULL | Original HTTP status |
| `response_body` | `jsonb` | NOT NULL | Sanitized replayable response body; must never contain password, verification token, continuation token, refresh token or access token |
| `created_at` | `timestamptz` | NOT NULL | UTC creation time |
| `expires_at` | `timestamptz` | NOT NULL; 24 hours after creation | Approved idempotency replay window |

Constraints and rules:
- Unique key: `(operation, scope_key, idempotency_key_hash)`.
- Same key and same request fingerprint within 24 hours replays the original status/body. Same key with a different fingerprint returns 409 and does not mutate domain state.
- Fingerprint the canonical validated request using HMAC-SHA-256 rather than an unkeyed digest. This matters for registration because the request contains a password; an unkeyed request hash could enable offline password guessing if the table leaked. Retain the referenced HMAC key version for at least the 24-hour replay window so retries can be verified after key rotation.
- Store only the safe API response. Registration returns the generic 202 response; setup returns the safe pending response. Do not store or replay one-time secrets or Set-Cookie values in this table.
- Claim the idempotency record, perform the domain mutation, insert any related local outbox event and persist the safe response in one Identity DB transaction. The unique key is the serialization point: a concurrent request waits for the winner to commit or roll back; after commit it compares the HMAC fingerprint and replays the safe result, while after rollback it may become the executor. Do not commit a separately visible IN_PROGRESS row unless a separate state/lease/timeout/abandoned-claim recovery protocol is designed and approved.
- PostgreSQL implementation details, transaction isolation/snapshot behavior, key expiry handling and concurrency/failure tests are specified in `IDENTITY-IDEMPOTENCY-ATOMICITY.md`. The product owner approved this single-local-transaction design on 6 December 2026. This remains a logical contract, not executable SQL.
- Retain records for at least the approved 24-hour replay window. Cleanup is asynchronous; an expired row must not be treated as a valid replay. Exact cleanup cadence is operational configuration.
- Do not add idempotency requirements to login, refresh, logout or resend-verification; their own state/rotation/throttling rules apply.

### 2.5 `outbox_events`

Identity and Workspace each own independent copies of this table. Never share one physical outbox table across service databases.

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `event_id` | `uuid` | PK; stable event identity |
| `aggregate_type` | `varchar(80)` | NOT NULL |
| `aggregate_id` | `uuid` | NOT NULL; Identity user ID or Workspace ID |
| `event_type` | `varchar(160)` | NOT NULL; exact versioned event name |
| `event_version` | `integer` | NOT NULL, greater than zero |
| `producer` | `varchar(100)` | NOT NULL; authenticated service identifier |
| `correlation_id` | `uuid` | NOT NULL |
| `envelope` | `jsonb` | NOT NULL; immutable shared event envelope |
| `occurred_at` | `timestamptz` | NOT NULL |
| `created_at` | `timestamptz` | NOT NULL |
| `published_at` | `timestamptz` | NULL until broker publisher confirm |
| `publish_attempts` | `integer` | NOT NULL default 0; check >= 0 |
| `next_attempt_at` | `timestamptz` | NULL or scheduled retry time |
| `lease_owner` | `varchar(120)` | NULL; dispatcher claim identity |
| `lease_until` | `timestamptz` | NULL; bounded dispatcher lease |
| `last_error_code` | `varchar(100)` | NULL; sanitized code only; no raw exception or secret |

Indexes and rules:
- Primary key on `event_id`; partial dispatch index on `(next_attempt_at, created_at)` where `published_at IS NULL`; diagnostic index on `(aggregate_type, aggregate_id, created_at)`.
- Insert the event in the same local transaction as the state transition it represents.
- Dispatcher claims rows with a concurrency-safe lease or `FOR UPDATE SKIP LOCKED`; publish with publisher confirms; set `published_at` only after confirm.
- A crash after broker publish but before marking published may duplicate delivery; consumers must be idempotent.
- Keep the immutable envelope so audited redrive preserves `eventId` and `correlationId`. Retention remains an operational decision.

### 2.6 `inbox_events`

Identity and Workspace each own independent copies of this table.

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `event_id` | `uuid` | PK; deduplication key |
| `event_fingerprint_version` | `smallint` | NOT NULL; currently version 1 |
| `event_fingerprint` | `bytea` | NOT NULL; 32-byte SHA-256 digest of canonical immutable event content |
| `event_type` | `varchar(160)` | NOT NULL |
| `event_version` | `integer` | NOT NULL, greater than zero |
| `producer` | `varchar(100)` | NOT NULL; verified producer identity |
| `correlation_id` | `uuid` | NOT NULL |
| `envelope` | `jsonb` | NOT NULL; original envelope for audit/replay |
| `received_at` | `timestamptz` | NOT NULL |
| `processed_at` | `timestamptz` | NULL |
| `status` | `varchar(20)` | NOT NULL; `RECEIVED`, `PROCESSED`, `QUARANTINED` |
| `failure_code` | `varchar(100)` | NULL; sanitized code only |

Rules:
- Unique `event_id` prevents duplicate processing only when paired with immutable-content comparison. Persist a versioned SHA-256 fingerprint computed from the validated immutable event representation using the canonicalization contract in `INBOX-EVENT-ID-CONFLICT-DETECTION.md` (RFC 8785/JCS); PostgreSQL `jsonb::text` is not the canonicalization algorithm.
- Same `event_id` + same fingerprint is a harmless redelivery and must not reapply domain/outbox effects. Same `event_id` + different fingerprint is an integrity conflict: retain it in a separate service-owned `inbox_event_conflicts` table, preserve the original inbox row, quarantine and alert, and never apply the conflicting payload.
- The conflict table uses a uniqueness key over event ID + fingerprint version + incoming fingerprint to aggregate repeated identical conflicting variants. It retains the observed exchange/routing key and sanitized reason. See `INBOX-EVENT-ID-CONFLICT-DETECTION.md` for logical columns, transaction behavior and tests.
- Inbox row, domain state change and any resulting outbox events commit in one local DB transaction.
- Acknowledge the broker only after commit.
- Invalid schema, unsupported version, untrusted producer, unknown user and conflicting provisioning identity are quarantined immediately; transient infrastructure errors use the approved retry schedule.
- Retention and payload minimisation must be defined in the data-retention/security policy.


### 2.7 `user_sessions`, refresh-token lineage and `login_audit`

The blueprint already defines `user_sessions` and `login_audit`. API-11 requires the session/token persistence to retain rotation lineage and safely support a lost-response retry. The following is the proposed logical extension; exact recovery grace duration and encryption/key lifecycle remain open for threat review. The blueprint's single `user_sessions.refresh_token_hash` field is refined into one row per generation in `refresh_session_tokens`; the session row represents the family. If a deployed baseline already contains the single hash column, migrate the active hash into the child table without invalidating sessions, and retire the legacy column only after a reviewed forward-compatible transition.

**`user_sessions` — one refresh-token family/session**

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK; refresh-token family ID |
| `user_id` | `uuid` | NOT NULL FK → `users.id` |
| `created_at` | `timestamptz` | NOT NULL |
| `last_used_at` | `timestamptz` | NOT NULL |
| `idle_expires_at` | `timestamptz` | NOT NULL; sliding 7-day idle expiry, capped by absolute expiry |
| `absolute_expires_at` | `timestamptz` | NOT NULL; 30 days after session creation |
| `revoked_at` | `timestamptz` | NULL until logout, reuse detection, account action or expiry |
| `version` | `bigint` | NOT NULL default 0; compare-and-rotate concurrency guard |

**`refresh_session_tokens` — one row per token generation**

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `id` | `uuid` | PK |
| `session_id` | `uuid` | NOT NULL FK → `user_sessions.id` |
| `generation` | `integer` | NOT NULL; unique within session |
| `token_hash` | `bytea` | NOT NULL UNIQUE; SHA-256 digest of opaque refresh token; 32 bytes |
| `issued_at` | `timestamptz` | NOT NULL |
| `consumed_at` | `timestamptz` | NULL until rotated |
| `revoked_at` | `timestamptz` | NULL unless invalidated |
| `replaced_by_token_id` | `uuid` | NULL or local FK → `refresh_session_tokens.id` |
| `retry_nonce_hash` | `bytea` | NULL; hash of the stable client nonce used for a same-request lost-response retry |
| `replacement_token_ciphertext` | `bytea` | NULL; encrypted replacement token retained only during the approved short recovery window, never plaintext |
| `recovery_key_id` | `varchar(64)` | NULL; encryption-key version identifier |
| `recovery_expires_at` | `timestamptz` | NULL; exact grace duration remains open |

Constraints and rules:
- Login creates a session only for an `ACTIVE` user. Never create a session for `PENDING_VERIFICATION` or `PENDING_SETUP`.
- Only token hashes are used for normal lookup/verification. A consumed token remains represented so reuse can be detected; a unique generation and token hash prevent duplicate lineage.
- Refresh rotation is one local transaction: conditionally consume the current token, insert its successor, update session activity/idle expiry and persist any retry-recovery envelope. Use row locking or an atomic compare-and-update; concurrent requests cannot create two descendants.
- Same consumed token plus same session and same nonce within the approved bounded grace may recover the already-created replacement from authenticated ciphertext. A different nonce/reuse attempt revokes the entire family. The exact grace duration, encryption algorithm, key custody, and deletion timing must be threat-reviewed and approved before implementation.
- Store replacement token ciphertext only for the short recovery window, encrypted with a managed key and key ID; never log or expose it except to the matching valid retry. Do not store access JWTs.
- Refresh idle expiry is 7 days and absolute expiry is 30 days, as approved in SEC-08. Idle expiry may slide on successful rotation but never exceed absolute expiry.
- Enforce `UNIQUE (session_id, generation)` and a partial unique index allowing only one unconsumed, unrevoked current token per session. The self-reference `replaced_by_token_id` is a local FK within the Identity database.
- Bind recovery ciphertext using authenticated encryption with associated data covering the session ID, consumed token ID and retry-nonce hash. This prevents ciphertext from being transplanted across sessions or retries; exact algorithm and key lifecycle remain subject to security review.
- `login_audit` records security-relevant events with minimized fields. Retention, access and optional IP/device signals remain subject to the privacy/retention decision.



## 3. Workspace database logical schema

Database: `workspace_db`  
Migration ownership: Workspace Service only.

### 3.1 `workspaces`

| Column | PostgreSQL type | Nullability / constraint | Meaning |
|---|---|---|---|
| `id` | `uuid` | PK | Workspace ID |
| `name` | `varchar(100)` | NOT NULL | Workspace display name |
| `workspace_type` | `varchar(20)` | NOT NULL; check | `PERSONAL` for this first slice |
| `base_currency` | `char(3)` | NOT NULL | Selected supported ISO 4217 code |
| `country_code` | `char(2)` | NOT NULL | Selected ISO 3166-1 alpha-2 code |
| `status` | `varchar(20)` | NOT NULL; check | `ACTIVE`, `SUSPENDED`, `ARCHIVED`; initial row is `ACTIVE` only when transaction commits |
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
- Initial Personal provisioning permits only the `OWNER` role; no other membership role is part of this slice.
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

Use the same logical columns, constraints and dispatch/deduplication semantics as Identity §2.5–2.6, but create and migrate independent Workspace-owned tables. The Workspace outbox stores `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1`; the Workspace inbox consumes `UserEmailVerified.v1`. Do not create shared cross-service outbox/inbox tables.

Indexes:
- Outbox partial dispatch index on unpublished rows.
- Inbox primary key on `event_id`.
- Provisioning unique constraints listed above.
- Membership unique index on `(workspace_id, user_id)`.

### 3.5 Workspace constraints and API mapping

- `workspaces.name` maps to API `displayName`; `workspace_type` is `PERSONAL` in this first slice; `base_currency` and `country_code` map directly to the approved API fields.
- Enforce ISO shape with check constraints (uppercase 3-letter currency and 2-letter country); validate supported code membership in application configuration.
- Workspace list returns only active memberships. A member may read minimal workspace metadata for `ACTIVE`, `SUSPENDED` or `ARCHIVED` workspaces according to API-04; financial operations against suspended/archived workspaces are denied server-side.
- Unknown and inaccessible workspace IDs have the same 404 behavior; this is an API authorization rule, not a cross-service lookup.

## 4. Transaction and state transition matrix

| Workflow step | Identity DB transaction | Workspace DB transaction | Event |
|---|---|---|---|
| Registration | Insert user as `PENDING_VERIFICATION`; store display and canonical email; create verification challenge and safe idempotency outcome in the same transaction | None | No Workspace provisioning event; verification delivery is dispatched only after commit through the approved notification integration |
| Resend verification | Revoke previous unconsumed challenge and create one replacement; commit before delivery | None | No Workspace provisioning event |
| Email verification | Consume one valid challenge; set `email_verified_at`; change user to `PENDING_SETUP`; create stable `provisioning_id`; issue continuation proof record | None | No `UserEmailVerified.v1` yet |
| Setup submission | Validate continuation proof and setup values; persist all setup fields; set provisioning status `REQUESTED`; insert `UserEmailVerified.v1` outbox row and safe idempotency outcome atomically | None | `UserEmailVerified.v1` |
| Refresh rotation | Atomically consume current refresh token, insert successor and update session expiry/activity; persist same-nonce encrypted recovery material for the bounded grace period | None | None |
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
| `V__identity_wp04_email_canonicalization` | Add/backfill canonical email key and unique constraint; preserve display email | Run canonical collision preflight with the approved Unicode/IDNA algorithm; stop for any collision; do not silently merge users |
| `V__identity_wp04_user_provisioning_fields` | Add missing user verification/provisioning/setup fields; make legacy display name optional if confirmed unused; add status/check/partial unique constraints and indexes | Existing rows backfill to a safe explicit state; no user is incorrectly marked verified or active |
| `V__identity_wp04_verification_tokens` | Create `email_verification_tokens` if not already present; hash uniqueness and user FK | Expiry/consumption and concurrent-use tests |
| `V__identity_wp04_setup_continuation_tokens` | Create continuation-token hash table and indexes | Hash-only persistence, user/workflow binding, approved 24-hour expiry/revocation |
| `V__identity_wp04_api_idempotency_records` | Create registration/setup idempotency records and expiry index | Same-key replay, different-payload 409, concurrency and 24-hour retention tests |
| `V__identity_wp04_refresh_session_lineage` | Extend user sessions and create refresh-token generation/recovery records | 7-day idle/30-day absolute expiry, rotation, reuse revocation and same-nonce lost-response threat/failure tests |
| `V__identity_wp04_outbox_events` | Create Identity-owned outbox and dispatch indexes | Atomic state+outbox integration test; concurrent dispatcher claim test |
| `V__identity_wp04_inbox_events` | Create Identity-owned inbox and deduplication key | Duplicate completion event and transaction rollback tests |

Use the project's established Flyway version prefix/sequence; the labels above are descriptive names, not literal version numbers. Each migration must be forward-only and independently reviewed. Email canonicalization must be a preflighted, separately reviewed migration; if a canonical collision exists, stop before adding uniqueness. Avoid destructive column changes or dropping legacy auth data.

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
- Email display values preserved; canonical email backfill uses the exact approved application algorithm and stops on collisions.
- Registration does not require a display name; no synthetic display-name backfill is introduced.
- Registration/setup idempotency records replay only safe responses and expire after 24 hours.
- Refresh token history detects reuse and supports same-nonce recovery without storing plaintext refresh tokens.
- Partial unique index behaviour for nullable Identity provisioning IDs.
- Workspace duplicate membership/provisioning prevention under concurrent transactions.
- Rollback of forced failures leaves no partial workspace, membership, provisioning row, inbox completion or outbox event.
- Re-run application startup against already-migrated schema without schema drift.

## 6. Decisions intentionally not fixed by this contract

The following remain open and must not be silently assigned values:
- Setup-continuation token TTL is approved at 24 hours; exact recovery/re-issuance operational flow remains to be tested.
- Retention/archival/deletion periods for verification challenges, continuation tokens, inbox and outbox envelopes.
- Supported ISO country/currency allowlists and workspace display-name character policy.
- Canonical email algorithm is approved by API-02; implementation library/version and collision remediation must be fixed during service-owner review.
- Existing status enums and how legacy disabled/locked users map to the WP-04 state machine.
- Exact Flyway version numbers and baseline migration strategy until service repositories and live schema are inspected.
- Outbox lease duration, batch size, polling interval, retry storage and alert thresholds.
- Whether quarantined event envelopes are retained in the inbox or copied to a restricted quarantine store; retention/security policy must decide.
- Exact refresh lost-response grace duration, recovery-ciphertext retention and encryption-key rotation mechanics.
- Exact database role/permission grants and backup/RPO/RTO configuration.

## 7. Acceptance criteria

1. Identity and Workspace databases are independently owned and migrated.
2. No cross-service SQL access, credentials or foreign keys exist.
3. Email verification only moves Identity to `PENDING_SETUP`; it does not enqueue Workspace provisioning.
4. Setup submission persists the selected country/currency/name and enqueues exactly one `UserEmailVerified.v1` event atomically.
5. Verification and continuation token material is stored only as hashes; verification and setup-continuation expiry follows the approved 24-hour policy.
6. Workspace's one-Personal-workspace-per-Identity-user invariant is enforced by database uniqueness.
7. Workspace, OWNER membership, provisioning row, inbox completion and both outbox events commit in one local transaction.
8. Identity activates the user only when the valid completion event and activation update commit in one Identity transaction.
9. Duplicate events and concurrent retries cannot create duplicate workspaces or memberships.
10. Migration tests prove fresh install, upgrade safety, constraints, transaction rollback and no cross-service references.
11. API-02 canonical email uniqueness and collision preflight are verified.
12. API-09 registration/setup idempotency replay and conflict semantics are verified.
13. SEC-08 refresh idle/absolute expiry, rotation and family reuse revocation are verified; API-11 recovery grace remains separately approved after threat review.

## 8. API decision reconciliation and approved database decisions — 5 December 2026

API-01–API-13 and SEC-01–SEC-16 are product-owner approved. DB-01–DB-10 are also product-owner approved as proposed. Revision 1.1 is the approved logical database baseline; actual Identity/Workspace service-owner review and the refinements in `PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md` remain required before executable Flyway SQL or production service implementation.

### Reconciliations made in revision 1.1

1. **API-02 canonical email:** separate `email` (submitted/display form) from `email_canonical` (unique login identity). The application performs trim, Unicode NFC, IDNA domain conversion and lowercase full-address normalization. Database `lower()`/citext is not a substitute. Canonical collision preflight must stop migrations for manual remediation.
2. **API-01 registration fields:** registration remains email/password only. The prior `display_name NOT NULL` proposal conflicted with the approved API. Display name is now optional/legacy; no synthetic value is backfilled.
3. **SEC-04/SEC-05 token policy:** verification and setup-continuation credentials have approved 24-hour lifetimes, hash-only persistence, and explicit resend invalidation. Setup continuation remains usable for status polling after provisioning completes until expiry.
4. **API-09 idempotency:** added Identity-owned `api_idempotency_records` for registration/setup, with hashed client keys, keyed request fingerprints, safe response replay and 24-hour expiry. No raw password or token is stored in the replay body.
5. **SEC-08/API-11 refresh persistence:** expanded the session model into refresh-token families and token generations. Store token hashes, not plaintext. Same-nonce lost-response recovery requires a short-lived encrypted replacement-token envelope; exact grace duration and key-management details remain open for threat review and explicit approval.
6. **API-04/API-05 Workspace constraints:** constrain the first slice to PERSONAL workspaces and OWNER memberships; workspace status values are ACTIVE/SUSPENDED/ARCHIVED. No membership mutation/invitation/Family/Business schema is added.
7. **Outbox/inbox ownership:** each service retains its own tables, event IDs, transaction boundaries and Flyway history. No shared table or cross-service foreign key is introduced.

### Approved database decisions — DB-01 through DB-10

| Decision | Approved database rule | Why it matters |
|---|---|---|
| DB-01 Email storage | `email` stores display form; `email_canonical` stores canonical account key with unique constraint | Aligns persistence with API-02 without losing submitted form |
| DB-02 Display name | No required display name at registration; legacy column nullable/unused in first slice | Aligns database with API-01 and prevents invented profile data |
| DB-03 Identity lifecycle | Enforce approved PENDING_VERIFICATION → PENDING_SETUP → ACTIVE lifecycle and provisioning invariants; preserve any confirmed legacy terminal statuses only | Prevents invalid activation and avoids inventing legacy states |
| DB-04 Token persistence | 24-hour verification and setup continuation tokens; 256-bit opaque values; SHA-256 hashes at rest; resend invalidates old verification token | Implements approved SEC-04/SEC-05 |
| DB-05 Idempotency persistence | Identity table with operation/scope/key hash, HMAC request fingerprint, safe response and 24-hour replay expiry | Implements API-09 and prevents duplicate registration/setup effects |
| DB-06 Refresh lineage | Session family + token generation history; 7-day idle/30-day absolute expiry; token hashes; same-nonce recovery ciphertext only for a bounded grace | Implements SEC-08/API-11 while preventing plaintext token storage |
| DB-07 Workspace uniqueness | One initial Personal workspace per external Identity user; unique provisioning ID/workspace ID; one OWNER membership; no external FK | Implements approved WP-04 provisioning invariants |
| DB-08 Outbox/inbox | Service-local event ID deduplication; domain state + inbox + outbox in one local transaction; publisher lease/confirm semantics | Prevents lost/duplicate cross-service effects |
| DB-09 Retention | Keep token/idempotency lifetimes as approved; do not invent outbox/inbox/audit/quarantine retention periods | Retention affects privacy, storage and replay safety |
| DB-10 Migration safety | Canonical-email collision preflight, expand/contract, additive forward migrations, clean install and upgrade tests | Existing data must not be silently rewritten or lost |

### Implementation blockers intentionally retained

- The repository backend remains a parent-only Maven project; Identity and Workspace service modules, deployed databases, schema baselines and Flyway histories do not yet exist. The proposed table shapes therefore cannot be reconciled to actual JPA mappings or deployed schemas yet.
- Do not create executable SQL, Flyway migration files, service modules or database roles until Identity/Workspace service-owner review is complete and the service module/bootstrap sequence is reviewed.
- The exact API-11 retry grace duration, recovery-ciphertext retention, encryption algorithm/key custody and key rotation remain open.
- Outbox/inbox/quarantine/audit retention, supported ISO allowlists, workspace display-name validation, database grants and backup/RPO/RTO remain open operational/security decisions.
- Email canonicalization implementation library/version and collision remediation must be pinned before the migration is authored.
- Identity email-delivery dispatch integration must be specified so the email is sent only after the registration/resend transaction commits; no unapproved event type or direct cross-service write is introduced.

**Approval record (5 December 2026):** The product owner explicitly approved DB-01 through DB-10 as proposed. This freezes the logical database baseline at revision 1.1, subject to the service-owner review and explicitly retained implementation blockers below. It does not authorize executable migrations or production implementation.

## 9. Implementation boundary

This document is a detailed database contract and migration specification only. It does not add executable Flyway SQL, alter a running database, or implement Identity/Workspace services. SQL migrations may be authored only after the current service code and schema baseline have been inspected and the migration plan reviewed.


## 10. Approval and next gate

- DB-01–DB-10: **approved by the product owner on 5 December 2026**, exactly as proposed in revision 1.1.
- Next: Identity and Workspace service-owner review of table ownership, local transaction boundaries, indexes/constraints, idempotency concurrency, refresh-token recovery threat model, outbox/inbox semantics and retention dependencies.
- The approved logical baseline is not executable SQL and is not a service-owner sign-off. Keep the unresolved API-11 recovery grace/key lifecycle and operational retention decisions open until threat/operations review.


## 11. Pre-implementation architecture review

The repository-level review is recorded in `PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md`. It confirms the approved service/database ownership boundaries and local transaction design, and records P1/P2 refinements for lifecycle constraints, idempotency concurrency, event trust/deduplication, publisher routing, retry/quarantine, refresh concurrency, continuation-token binding, membership lifecycle, notification delivery and canonicalization. This review is not actual service-owner sign-off; accountable owners must review and close the findings before implementation.
