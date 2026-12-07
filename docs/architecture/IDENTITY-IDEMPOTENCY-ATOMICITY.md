# Identity API Idempotency — Atomic Transaction Contract

**Status:** Product-owner approved logical transaction design (6 December 2026); Identity service-owner review and executable PostgreSQL tests pending  
**Date:** 5 December 2026  
**Applies to:** API-09, POST /api/v1/auth/register, POST /api/v1/auth/setup  
**Persistence owner:** Identity Service / identity_db

> This document defines logical transaction semantics. It is not executable SQL or service code. Final behavior must be verified against the actual Identity persistence implementation and PostgreSQL integration tests.

## 1. Decision

Use a **single Identity database transaction** for idempotency-key claim, domain mutation, related outbox insert and safe response persistence.

Do not commit a separately visible IN_PROGRESS row. The existing logical schema has no state, lease, owner, timeout or abandoned-claim recovery protocol; adding a committed claim would create a new recovery problem without improving correctness for the current API scope.

The unique idempotency key is the serialization point. PostgreSQL's unique constraint arbitrates concurrent requests with the same key. A contender waits for the winning transaction to commit or roll back; it then either replays the committed result or becomes eligible to execute.

## 2. Key identity and request fingerprint

The unique key is:

    (operation, scope_key, idempotency_key_hash)

- operation is the stable operation identifier: REGISTER or SETUP.
- scope_key is the approved operation scope: a constant anonymous registration scope for REGISTER, and the authenticated/continuation-bound Identity user scope for SETUP.
- idempotency_key_hash is SHA-256 of the client-supplied high-entropy Idempotency-Key. Never store the raw key.
- request_fingerprint is HMAC-SHA-256 over a canonical, validated representation of the operation and request. It is not a plain digest because registration includes a password.
- fingerprint_key_id identifies the HMAC key version. Every key version needed to validate a replay must remain available for at least the full 24-hour replay window.

Canonicalization must be deterministic and versioned. It must include all semantically relevant validated request fields and the operation/scope, and exclude transport-only values such as trace IDs, request timestamps, header ordering and JSON property order. Password bytes must be included in the HMAC input without persisting the raw password or a reversible representation. Do not log the canonical payload or fingerprint input.

For setup, the fingerprint must cover the canonical validated country, base currency and workspace display name, bound to the intended user/provisioning workflow. A different setup payload under the same key is a conflict, not a second setup attempt.

## 3. Transaction protocol

### 3.1 Common request path

1. Validate request shape, authentication/continuation scope, Idempotency-Key presence/format and operation eligibility. Do not mutate domain state yet.
2. Canonicalize the validated request and compute the HMAC fingerprint using the active fingerprint key version.
3. Begin one Identity DB transaction.
4. Attempt to insert the idempotency record using the unique key. The record, domain mutation and response are not externally visible until the transaction commits.
5. If this transaction owns the new unique key:
   - Perform the domain operation with the required row locks/optimistic version checks.
   - Insert all required local outbox event(s) in this same transaction.
   - Construct the approved safe API response and persist its status/body in the idempotency row.
   - Commit once. Only after commit may the HTTP response be returned as a completed operation.
6. If another transaction already owns the unique key:
   - Let the unique-index conflict wait for the competing transaction to resolve.
   - If the competitor commits, read the now-committed idempotency row in a fresh statement/snapshot and compare the fingerprint using the row's fingerprint_key_id.
   - If fingerprints match and the row is within its 24-hour replay window, return the stored status/body without repeating domain or outbox work.
   - If fingerprints differ, return the approved 409 idempotency conflict and do not mutate domain state.
   - If the competing transaction rolls back, PostgreSQL allows the waiting insert to proceed; this request becomes the executor.
7. On any failure before commit, roll back the idempotency row, domain mutation and outbox insert together. A retry with the same key may then execute.
8. If the database commit succeeds but the HTTP response is lost, a retry with the same key/fingerprint replays the committed response.

### 3.2 PostgreSQL isolation and visibility

- The implementation must use a concurrency pattern that is correct at the chosen isolation level. The baseline expectation is PostgreSQL READ COMMITTED unless a service-level decision selects and tests another level.
- A typical implementation may use INSERT ... ON CONFLICT DO NOTHING RETURNING ... followed by a separate SELECT statement when no row was inserted. Under READ COMMITTED, the conflicting insert may wait for the other transaction; the subsequent statement obtains a fresh snapshot and can read the committed winner.
- Do not assume a single statement's snapshot will always expose the conflicting row after ON CONFLICT DO NOTHING; test the exact SQL/driver/transaction behavior.
- At stronger isolation levels, serialization failures may occur. Retry the entire transaction only for classified retryable database errors, with a bounded retry policy. Never retry a partially committed operation.
- Do not hold a transaction open while sending email, publishing directly to RabbitMQ, calling another service or waiting for user interaction. Persist durable outbox intent locally and perform external delivery asynchronously.

## 4. Operation-specific atomic work

### 4.1 REGISTER

Within the same transaction:

- Claim the REGISTER idempotency key.
- Apply canonical email uniqueness and generic duplicate-registration behavior.
- If eligible for a new pending account, insert the Identity user in PENDING_VERIFICATION and the verification challenge hash according to the approved lifecycle.
- Persist any durable notification handoff/outbox record only after its event/contract is separately approved; this document does not invent a notification event or direct database coupling.
- Store the generic safe 202 response.
- Commit.

If the email already belongs to an account, apply the approved API-10 generic behavior and persist the safe result for this idempotency key. Do not create a second user or duplicate verification delivery. Resend remains a separate operation and is not made idempotent by API-09.

### 4.2 SETUP

Within the same transaction:

- Claim the SETUP idempotency key in the user/provisioning scope.
- Lock or version-check the Identity user and validate the continuation token against both user ID and current provisioning ID.
- Confirm the user is PENDING_SETUP with provisioning NOT_REQUESTED, or handle an exact previously completed replay through its idempotency record.
- Persist all three setup values and change provisioning status to REQUESTED.
- Insert exactly one UserEmailVerified.v1 outbox event using the same stable provisioning ID/correlation context.
- Store only the safe pending response.
- Commit.

A same-key/different-payload request returns 409 and changes nothing. A different key after setup is already requested must not create another provisioning event; return the operation's approved conflict/already-submitted behavior without mutating the existing workflow. Exact HTTP code/message for this different-key case must remain aligned with the frozen OpenAPI contract and be confirmed in contract tests.

## 5. Expiry and cleanup

- Replay validity is 24 hours from original record creation, as already approved.
- An expired record is not a valid replay. The application must not return an old response as if the key remained valid.
- Cleanup is asynchronous and may delete expired rows after the replay window; exact cleanup cadence remains operational configuration.
- If an expired row still exists and occupies the unique key, the implementation must handle it deliberately in a transaction: safely replace/delete the expired record under row lock or return the API's documented expired-key behavior. Never bypass the unique key by executing a duplicate mutation while the stale row remains.
- The API contract should define whether a client may reuse an expired key. Recommended behavior: clients generate a new key for a new attempt after the 24-hour replay window; expired keys are not guaranteed replay. Reuse policy and exact response remain to be confirmed with the Identity/API owner.

## 6. Failure and concurrency outcomes

| Scenario | Required outcome |
|---|---|
| Same key + same payload; first request commits | Second request replays exact stored safe status/body; one mutation/outbox |
| Same key + different payload; first commits | Second returns 409; no second mutation/outbox |
| Same key; first transaction rolls back before commit | Waiting request may claim and execute; one committed mutation/outbox |
| Server crashes before transaction commit | Database rollback removes claim, mutation and outbox together; retry may execute |
| Server crashes after commit before HTTP response | Retry reads committed record and replays response |
| Database connection drops during commit with unknown outcome | Client retries same key; service resolves by reading idempotency record; never assume rollback |
| Two requests race with different payloads under same key | Unique-key winner commits one fingerprint; loser compares and returns 409 |
| Two different keys submit setup concurrently | User row/version guard permits only one transition and one outbox event; other request receives the documented state conflict |
| Outbox publish fails after API transaction commits | API result remains committed; outbox dispatcher retries independently; do not roll back API state |
| Response body would contain a one-time secret | Do not persist/replay that secret; API-09 replay body must remain sanitized |

## 7. Data and security invariants

- The idempotency record, domain state and outbox event share one local DB transaction and one commit boundary.
- No external side effect is performed inside the transaction.
- Unique key remains (operation, scope_key, idempotency_key_hash).
- Fingerprint remains HMAC-SHA-256, with versioned key retention covering the replay period.
- Response body/status must be safe to persist and replay; no password, verification token, setup continuation token, access/refresh token, cookie or secret.
- Idempotency keys are not authentication credentials. They do not grant account access.
- Logs/metrics must not contain raw idempotency keys, request bodies, passwords, tokens or HMAC input. Safe diagnostics may include operation, hashed/correlation-safe key identifier, replay/conflict outcome and trace ID.
- No cross-service transaction or shared idempotency table is introduced.

## 8. Required executable acceptance tests

1. Parallel same-key/same-payload REGISTER: one user, one verification challenge, one durable notification handoff (once approved), one committed idempotency result; all callers receive same safe result.
2. Parallel same-key/different-payload REGISTER: one committed outcome; loser receives 409; no duplicate user.
3. Parallel same-key/same-payload SETUP: one transition to REQUESTED, one setup tuple and one UserEmailVerified.v1 outbox event.
4. Parallel same-key/different-payload SETUP: one winner; loser receives 409; no mutation from loser.
5. Winner transaction forced to roll back before commit: waiting contender executes and commits exactly once.
6. Process termination before commit: no partial idempotency row, user/setup mutation or outbox event remains.
7. Simulated lost HTTP response after commit: retry replays stored status/body and creates no duplicate effects.
8. Connection loss during commit with unknown result: retry resolves committed versus rolled-back outcome without duplicate effects.
9. Outbox dispatcher unavailable after commit: API response remains stable and outbox record remains retryable.
10. Fingerprint key rotation: a request created with an older still-valid key version can be replayed within the 24-hour window.
11. Expired record still present during cleanup lag: no duplicate execution and no false replay.
12. Different Idempotency-Key values racing on one user's setup state: only one state transition/outbox event.
13. Tests run against PostgreSQL 17.12, not only an in-memory substitute, because unique-index waiting, transaction snapshots and rollback behavior are central to this contract.

## 9. Owner review and closure

| Item | Owner | Status |
|---|---|---|
| Single-transaction claim + mutation + outbox + safe response | Product owner | Approved 6 December 2026 |
| PostgreSQL unique-conflict waiting and snapshot behavior | Identity service owner | Pending implementation review and PostgreSQL tests |
| Canonical request serialization and HMAC key rotation | Identity/security owner | Pending |
| Expired-key reuse/response policy | Identity/API owner | Pending |
| REGISTER notification handoff semantics | Notification + Identity owners | Separate R-10 dependency; not decided here |
| Concurrency, rollback and lost-response test evidence | Identity service owner | Not implemented |

**Product-owner decision:** Approved 6 December 2026. FinSight will use one short local Identity DB transaction for the idempotency claim, domain mutation, local outbox insert and safe response. Cross-service consistency remains Saga/Outbox/Inbox with independent local transactions; no global ACID/XA transaction is introduced.

**Remaining exit conditions:** Identity service owner approves the PostgreSQL implementation strategy, canonical fingerprint definition, expiry behavior and executable concurrency/failure tests. This approval does not authorize production code or migrations by itself.

## 10. References

- docs/architecture/WP-04-DATABASE-CONTRACTS.md — §2.4 logical idempotency table.
- contracts/openapi/identity-v1.yaml — API-09 registration/setup idempotency.
- docs/architecture/IDENTITY-LIFECYCLE-STATE-MATRIX.md — R-01 approved lifecycle invariants.
- docs/architecture/PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md — R-02 finding.
