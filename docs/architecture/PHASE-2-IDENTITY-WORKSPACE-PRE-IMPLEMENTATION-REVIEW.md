# Phase 2 — Identity and Workspace Pre-implementation Architecture Review

**Status:** Architecture pre-review completed; actual Identity/Workspace service-owner sign-off remains pending  
**Date:** 5 December 2026  
**Scope:** WP-04 provisioning, approved API-01–API-13, SEC-01–SEC-16, DB-01–DB-10, logical persistence, event delivery and service boundaries  
**Governing design:** FinSight Product Architecture Blueprint v1.2 and the approved WP-04 contracts

> This is a repository-level architecture review performed before runnable Identity and Workspace services exist. It is not a claim that the future service owners, an independent security reviewer, or an operations owner have signed off. It does not change the product-owner approvals already recorded and does not authorize production implementation.

## 1. Review outcome

The high-level design is sound and preserves the approved microservices architecture:

- Identity owns credentials, verification, activation and its own database.
- Workspace owns workspaces, memberships and provisioning and its own database.
- Cross-service references are opaque IDs; there are no cross-database foreign keys or direct database calls.
- Provisioning uses service-local transactions and versioned events; no distributed database transaction is required.
- Workspace creation, OWNER membership, provisioning record, inbox completion and both Workspace outbox events are designed to commit together.
- Identity activation occurs only after the valid completion event is committed locally.
- The approved PERSONAL/OWNER first slice and no-login-before-ACTIVE invariant are preserved.

**Review verdict:** the logical baseline is suitable to proceed into detailed service-owner review, but it is not yet implementation-ready. Resolve the P1 contract clarifications below before writing service code or executable migrations. P2 items must be resolved before production acceptance or the migration is frozen.

## 2. Findings requiring resolution

### R-01 — Identity lifecycle needs a complete cross-column constraint matrix

**Priority:** P1 — before implementation  
**Area:** Identity schema / DB-03  
**Status:** Product owner approved the proposed four-state lifecycle matrix and logical constraint design on 5 December 2026. Identity service-owner review and baseline inspection remain pending.

The approved contract now has a dedicated four-state matrix and exhaustive logical CHECK design covering the normal lifecycle statuses:

| Identity status | Email verified | Provisioning status | Provisioning ID | Setup fields | Workspace references |
|---|---|---|---|---|---|
| PENDING_VERIFICATION | absent | NOT_REQUESTED | absent | all absent | both absent |
| PENDING_SETUP — setup not submitted | present | NOT_REQUESTED | present | all absent | both absent |
| PENDING_SETUP — provisioning requested | present | REQUESTED | present | all present | both absent |
| ACTIVE | present | PROVISIONED | present | all present | both present |

The refinement also defines:
- Setup values as an all-NULL/all-present tuple, including shape/non-blank/length checks.
- Workspace and OWNER-membership references as an all-NULL/all-present pair.
- A stable, unique provisioning ID assigned at verification.
- Exhaustive allowed alternatives for each normal status, plus an explicit no-guessing gate for legacy terminal/disabled statuses.
- Allowed and forbidden transitions, application/event guards, and positive/negative PostgreSQL tests.

**Remaining work:** Identity service owner must inspect the actual enum, persistence mapping, tests, database constraints and baseline rows; explicitly map every discovered terminal/disabled status; then approve the final named constraints and tests. No terminal status names have been invented and no executable SQL has been created.

**Acceptance evidence:** constraint tests for every allowed and forbidden combination, plus upgrade tests proving no existing user is incorrectly activated or demoted.

### R-02 — Idempotency concurrency must be defined as one atomic transaction

**Priority:** P1 — before implementation  
**Area:** Identity api_idempotency_records / API-09  
**Status:** Product owner approved the single-local-transaction design on 6 December 2026; Identity service-owner review and executable PostgreSQL tests remain pending.

The table describes concurrency-safe claims and replay but has no IN_PROGRESS state, lease or recovery fields. The selected design is one Identity DB transaction for the idempotency-key claim, domain mutation, outbox insert and safe response outcome.

**Approved refinement:**

- One transaction claims the unique (operation, scope_key, idempotency_key_hash), performs registration/setup state change, inserts local outbox event(s), stores sanitized response and commits once.
- PostgreSQL unique-key conflict is the serialization point. A concurrent contender waits for the first transaction; after commit it compares the HMAC fingerprint and replays, while after rollback it may become executor.
- No separately committed IN_PROGRESS record. Adding one would require a distinct state/lease/timeout/abandoned-claim recovery protocol and separate approval.
- Same key/different fingerprint returns 409 with no domain mutation.
- The detailed contract covers READ COMMITTED visibility, fresh-statement lookup after ON CONFLICT DO NOTHING, commit ambiguity, expired records, HMAC key retention, REGISTER/SETUP transaction contents and executable concurrency/failure tests.

**Product-owner decision:** Approved 6 December 2026. This is one local Identity transaction, not a global transaction across microservices. Cross-service consistency remains Saga/Outbox/Inbox, with each service owning its own local transaction. No XA/two-phase commit is introduced.

**Acceptance evidence:** parallel same-key/same-payload tests, parallel same-key/different-payload tests, winner rollback/crash tests, lost-response/unknown-commit tests, expiry/key-rotation tests, and proof that only one domain mutation/outbox event occurs. PostgreSQL 17.12 integration tests are required.

### R-03 — Event producer identity cannot be trusted from the JSON envelope

**Priority:** P1 — before implementation  
**Area:** RabbitMQ trust / inbox validation / SEC-15  
**Status:** Product-owner approved 6 December 2026; messaging/security owner validation and broker integration evidence pending.

The event envelope's `producer` field is data supplied by the publisher; it is not proof of the publisher's identity. A consumer must not authorize activation merely because the payload says it came from Workspace Service. Standard AMQP deliveries do not expose a cryptographically trustworthy identity of the original publisher's authenticated connection to the consumer.

**Required refinement now specified:**

- Each deployable service receives unique broker credentials (or a uniquely mapped client certificate identity); TLS protects deployed broker connections.
- Broker ACLs restrict service principals to their own exchanges and queues. Topic permissions or an equivalent broker-enforced routing boundary must restrict routing-key namespaces; exchange-level write permission alone is not event-type-level isolation.
- Application principals cannot manage exchanges, queues, bindings, users or permissions. Platform-controlled IaC owns topology.
- Consumers validate actual delivery exchange/routing key, event type/version/schema and envelope producer consistency. The envelope producer remains an assertion, never the authentication root.
- The broker is the trust boundary for the initial deployment. End-to-end event signatures are conditional on an untrusted broker/federation or a threat model requiring protection from broker administrators; do not invent a signature field/algorithm without that review.

**Acceptance evidence:** integration tests against the selected RabbitMQ 4.4.x configuration for cross-exchange publish denial, unauthorized routing-key denial, queue isolation, management-plane denial, TLS validation, forged envelope producer quarantine and no business mutation/activation.

The exact RabbitMQ permission plugin/configuration, credential/certificate lifecycle, effective topology and service-owner validation remain pending. No broker security configuration is claimed implemented.

### R-04 — Duplicate event IDs with different content must be detected

**Priority:** P1 — before implementation  
**Area:** Inbox deduplication / DB-08
**Status:** Detailed logical contract drafted in `INBOX-EVENT-ID-CONFLICT-DETECTION.md`; product-owner and Identity/Workspace service-owner review pending.

A primary key on `event_id` safely deduplicates normal redelivery only when the repeated event is byte-for-byte or semantically the same event. The current contract does not define what happens if the same ID is presented with a different producer, type, version, correlation ID or payload.

**Required refinement:**

- Retain a canonical event fingerprint (or enough immutable envelope fields to compare) with the inbox record.
- If an existing `event_id` arrives again with the same immutable identity/fingerprint, treat it as a duplicate and acknowledge according to the consumer protocol.
- If the same ID arrives with different content or producer identity, quarantine it and raise a security/operations signal. Never silently treat it as a harmless duplicate or activate a user.

**Required refinement now specified:** RFC 8785/JCS canonicalization of immutable event identity/content; SHA-256 domain-separated fingerprint persisted per inbox row; a service-owned `inbox_event_conflicts` table retains conflicting variants without overwriting the original inbox record; conflict quarantine commits before broker acknowledgement; transient persistence failures are retried. R-03 route authentication remains a separate prerequisite.

**Acceptance evidence:** same-event redelivery (including reordered JSON keys and changed transport metadata) is idempotent; same-ID/different-payload, producer, type, version, correlation ID or aggregate identity is durably quarantined; concurrent deliveries and rollback paths are tested against PostgreSQL 17.12.

### R-05 — Publisher confirms alone do not prove the intended queues received a route

**Priority:** P1 — before implementation  
**Area:** Outbox dispatcher / RabbitMQ

The contract says an outbox row is marked published after publisher confirm. A broker confirm proves broker acceptance, but without mandatory routing/return handling and topology validation it does not prove the message matched the intended consumer bindings.

**Required refinement:**

- Publish with mandatory routing (or an equivalently verified routing strategy) and handle returned/unroutable messages.
- Mark the outbox row published only after a positive publisher confirm and no unroutable return for that publish.
- Validate required exchange/queue bindings as part of deployment/topology tests; a message routed to some queue is not proof that every required consumer binding exists.
- Define lease expiry/reclaim and retry scheduling so a crashed dispatcher cannot strand an unpublished row.

**Acceptance evidence:** broker confirm success, unroutable return, missing binding, dispatcher crash before publish, crash after broker acceptance but before DB update, and concurrent dispatcher tests.

### R-06 — Retry and quarantine must remain durable even for malformed messages

**Priority:** P1 — before implementation  
**Area:** Inbox, retry queues and DLQ

The inbox envelope is stored as `jsonb`. A malformed JSON body cannot be represented there, and the current contract does not fully specify when the original delivery is acknowledged relative to retry/quarantine publication.

**Required refinement:**

- Define a durable quarantine path that can retain the raw message bytes and relevant sanitized broker headers for invalid JSON/schema, unsupported versions and untrusted publishers. This may be a restricted quarantine store or a broker DLQ with an explicit retention/inspection policy; it need not be a general-purpose business table.
- Acknowledge the original message only after successful local processing commit, or after the retry/quarantine copy is durably accepted under the chosen broker guarantee.
- If retry uses republishing, confirm the retry publish before acknowledging the original. If relying on broker dead-lettering, configure and test the required at-least-once dead-letter guarantees for the selected RabbitMQ queue type.
- Preserve original event and correlation IDs during retry/redrive; redrive must be authorized and audited.

**Acceptance evidence:** malformed JSON, schema-invalid event, unsupported version, transient DB outage, consumer crash before/after commit, retry-publish failure, DLQ failure and audited redrive tests.

### R-07 — Refresh-token retry needs an explicit browser concurrency contract

**Priority:** P1 — before implementation  
**Area:** API-11 / SEC-09 / refresh-session persistence

The server-side same-token/same-nonce recovery proposal is reasonable, but the browser contract does not yet define how the same nonce survives a lost response or how multiple tabs avoid sending different nonces for the same refresh-token family. Two legitimate tabs refreshing concurrently with different nonces could be treated as token reuse and revoke the family.

**Required refinement:**

- Define a single-flight refresh strategy across tabs/windows for one browser session.
- Define where the client keeps the operation nonce long enough to retry the same refresh after a network timeout or page reload. The nonce is not the refresh credential, but its storage and lifecycle still require security review.
- Define the server response for same-token/same-nonce retry, same-token/different-nonce race, retry after grace expiry, and a genuinely stolen/replayed token.
- Keep the grace duration, AEAD algorithm, recovery-key custody/rotation and ciphertext deletion timing open until the threat review explicitly approves them. Do not implement an arbitrary grace period.

**Acceptance evidence:** simultaneous multi-tab refresh, response lost after server commit, browser reload during retry, duplicate same-nonce retry, different-nonce race, grace expiry and confirmed token theft/reuse tests.

### R-08 — Setup continuation token must be bound to the current provisioning workflow

**Priority:** P2 — before migration freeze  
**Area:** Identity token schema / DB-04

The table stores both `user_id` and `provisioning_id`, and the prose says they must match the user's current workflow. The schema currently shows a user FK only, so the cross-column binding is primarily an application invariant.

**Required refinement:**

Prefer a composite uniqueness/FK relationship from `setup_continuation_tokens(user_id, provisioning_id)` to the matching `users(id, provisioning_id)`, if compatible with the final schema. Otherwise require the user row to be locked/version-checked and the provisioning ID compared in the same transaction on every setup/status operation. A token for an earlier workflow must never authorize a later workflow.

**Acceptance evidence:** wrong-user, stale-provisioning-ID, replaced-token, expired-token and concurrent setup submission tests.

### R-09 — Workspace membership lifecycle and one-time provisioning lifetime are underspecified

**Priority:** P2 — before migration freeze  
**Area:** Workspace schema / DB-07

The membership table says `status` follows an “approved membership lifecycle” but does not enumerate its values or transitions. The unique `identity_user_id` on `personal_workspace_provisioning` also makes the one-workspace rule permanent, including after archival/deletion.

**Required refinement:**

- Define the membership status values and which values count as active membership for list/detail authorization.
- Define whether archiving a workspace preserves its membership and whether a future restore reuses the same workspace.
- Explicitly decide whether one Personal workspace per Identity user means one for the lifetime of the Identity user (recommended for this first slice) or whether a future replacement workflow is allowed. Do not delete the provisioning identity record in a way that permits accidental duplicate provisioning.

**Acceptance evidence:** active/inactive membership authorization tests, archived-workspace metadata tests and duplicate/replayed provisioning after archive/restore tests.

### R-10 — Registration and resend email delivery needs a concrete post-commit integration

**Priority:** P1 — before implementation  
**Area:** Identity ↔ Notification integration

The transaction matrix correctly says email delivery happens only after the Identity transaction commits, but the actual durable handoff is not yet specified. The project includes a Notification Service, but no approved notification event/API or delivery contract is identified here.

**Required refinement:**

- Specify the Identity-owned durable post-commit handoff and Notification Service contract before implementation.
- Define token delivery without putting raw tokens in logs, general event history or idempotency response storage.
- Define retry, duplicate-send suppression, delivery failure and resend invalidation behavior.
- Do not add an unapproved event type or allow Notification Service to read Identity DB directly.

**Acceptance evidence:** commit-before-send, dispatcher crash, duplicate notification, mail-provider outage, token invalidation during queued delivery and safe resend tests.

### R-11 — Canonical email implementation and PostgreSQL types need final pinning

**Priority:** P2 — before migration freeze  
**Area:** DB-01 / migration

The approved normalization behavior is clear at the policy level, but the library/version and precise IDNA/Unicode behavior remain open. The 320-character column limit should not be treated as a substitute for the relevant email octet-length validation. Workspace `char(3)`/`char(2)` columns can also introduce padded-value handling at the persistence/API boundary.

**Required refinement:**

- Pin the canonicalization library and Unicode/IDNA profile/version; define SMTPUTF8/local-part support and enforce the chosen maximum in the application and migration preflight.
- Use exactly the same implementation for registration, login, uniqueness checks and migration collision reports.
- Prefer `varchar(3)` and `varchar(2)` with explicit uppercase/shape CHECK constraints for currency/country, avoiding fixed-width padding in API mapping.
- Do not alter the already approved policy of lowercasing the full canonical address or introduce provider-specific dot/plus rewriting.

**Acceptance evidence:** Unicode/NFC, IDNA, case, whitespace, boundary-length, unsupported-character and migration-collision fixtures shared by registration/login/migration tests.

## 3. Decisions that correctly remain open

These are not defects to fill with guesses. Keep them open until the accountable reviewers approve them:

- API-11 retry grace duration, recovery ciphertext retention, AEAD algorithm, key custody, rotation and emergency key invalidation.
- Outbox/inbox/quarantine/audit retention and deletion policy.
- Numeric rate limits, actual deployment Origin/CORS allowlist, issuer/audience values and operational alert thresholds.
- Supported country/currency allowlists and workspace display-name validation policy.
- Database grants, backup/restore, RPO/RTO and operational ownership.
- Email canonicalization library/profile pin and remediation process for any existing canonical collisions.
- Membership status lifecycle and Personal workspace archival/recreation policy.

## 4. Review checklist by owner

| Area | Required accountable reviewer | Exit evidence |
|---|---|---|
| Identity state machine, idempotency, token tables | Identity service owner | Approved state matrix, concurrency and token tests |
| Workspace uniqueness, membership lifecycle, provisioning transaction | Workspace service owner | Approved lifecycle/uniqueness rules and PostgreSQL integration tests |
| Event trust, outbox/inbox, retry/DLQ | Identity + Workspace owners and platform/messaging owner | Authenticated producer model, routing/retry failure tests, audited redrive |
| Refresh recovery, CSRF and token key lifecycle | Security owner | Threat model and approved client/server retry protocol |
| Notification delivery | Identity + Notification owners | Versioned handoff contract, durable delivery/retry tests |
| Retention, grants, backup and recovery | Data/operations owner | Approved retention schedule, least-privilege grants and restore evidence |

## 5. Repository and implementation boundary

At this review point the backend remains a parent-only Maven project. Identity and Workspace service modules, service database baselines, Flyway histories, runtime event consumers, broker topology and API endpoints do not exist in the repository. Consequently:

- This review is based on the approved logical contracts and repository documentation, not inspection of running services or deployed schemas.
- No executable SQL, Flyway migration, production module, endpoint or broker configuration is created by this review.
- Product-owner approvals API-01–API-13, SEC-01–SEC-16 and DB-01–DB-10 remain intact. This report identifies refinements and missing accountable-owner decisions; it does not silently amend those approvals.
- Actual Identity/Workspace service-owner sign-off must be obtained after the responsible owners review this report and the final detailed contracts.

## 6. Recommended next sequence

1. Resolve P1 refinements R-01 through R-07 and R-10 in the relevant contracts.
2. Resolve P2 refinements R-08, R-09 and R-11 before freezing migrations.
3. Obtain explicit Identity, Workspace, Notification, messaging/platform, security and data/operations owner sign-offs for their respective areas.
4. Only then create service modules and inspect the real Flyway baseline strategy; author SQL against those actual modules and validate on PostgreSQL 17.12.
5. Implement the event-driven lifecycle with contract, concurrency, failure-injection, security and browser E2E tests.

