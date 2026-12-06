# Inbox Event Identity and Conflict Detection Contract

**Status:** Product-owner approved 6 December 2026; Identity/Workspace service-owner review and executable evidence pending  
**Date:** 6 December 2026  
**Scope:** Detecting event ID reuse with different immutable content in Identity and Workspace inboxes  
**Applies to:** All event consumers; initially Identity and Workspace provisioning

## 1. Problem and decision

An inbox primary key on `event_id` prevents normal duplicate processing, but a uniqueness conflict alone cannot distinguish:
- a legitimate broker redelivery of the same immutable event; from
- an event ID reused with a different producer assertion, event type, version, correlation ID, aggregate identity, timestamp or payload.

Each service-owned inbox must retain a cryptographic fingerprint of the immutable event identity and content. The consumer compares the incoming fingerprint with the fingerprint stored for the existing `event_id`.

- **Same event ID + same fingerprint:** legitimate duplicate delivery. Do not reapply domain effects or emit another outbox event. Acknowledge only after confirming the existing inbox outcome is durably committed.
- **Same event ID + different fingerprint:** event identity conflict. Do not overwrite the original inbox row, do not process the new content, durably quarantine the conflicting delivery and raise a security/operations signal.
- **Same event ID + same fingerprint but original event is not in a terminal outcome:** follow the inbox processing/recovery protocol; do not acknowledge a state that may still require processing. The baseline transaction commits inbox + domain mutation + resulting outbox atomically, so a normal committed inbox record should already represent a committed outcome.

The inbox remains service-local. No cross-service database access or global transaction is introduced.

## 2. Canonical immutable event representation

Use a documented deterministic JSON canonicalization algorithm, preferably RFC 8785 JSON Canonicalization Scheme (JCS), after strict envelope/schema validation. The implementation must use a maintained, reviewed library and pass published canonicalization test vectors. Do not rely on language-native map iteration order, PostgreSQL `jsonb::text` formatting, whitespace stripping or ad hoc recursive key sorting as a substitute for a specified canonicalization algorithm.

The fingerprint input is a domain-separated canonical representation of the validated immutable event fields:

- `eventId`
- `producer` (envelope assertion; not authentication evidence)
- `eventType`
- `eventVersion`
- `aggregateType`
- `aggregateId`
- `correlationId`
- `occurredAt`
- `payload`

The canonicalization contract must specify exact JSON property names, string encoding, timestamp representation, UUID normalization and numeric constraints consistently with the versioned event schema. Reject duplicate JSON object member names and invalid/non-finite numeric values before canonicalization. Unknown extension fields must either be schema-rejected or explicitly included in the canonical fingerprint; never silently exclude an immutable field that could alter event meaning.

Compute:

```
SHA-256(
  UTF-8("finsight:event-inbox:fingerprint:v1\n")
  || JCS(validated_immutable_event_representation)
)
```

Persist the 32-byte digest as `bytea`. The fingerprint is an integrity/comparison value, not a signature and not proof of publisher identity. R-03 broker authentication and trusted route validation remain separate prerequisites.

Exclude transport-only metadata that can legitimately vary on redelivery, such as broker delivery tag, redelivery flag, consumer tag, queue name and broker timestamps. These fields are not part of the immutable event envelope. If a future event contract introduces an immutable field, update the fingerprint version/spec and migration/compatibility plan before rollout.

## 3. Inbox schema refinement

Add to each service-owned `inbox_events` table:

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `event_fingerprint_version` | `smallint` | NOT NULL; currently 1 |
| `event_fingerprint` | `bytea` | NOT NULL; exactly 32 bytes for version 1 |

Retain the existing `event_id` primary key and original validated envelope. The event type/version and producer assertion remain stored as separately queryable columns. Add a check constraint for supported fingerprint version and digest length.

Do not make the fingerprint nullable for newly accepted events. Existing rows during a future rollout require an explicit migration/backfill strategy: recompute from the stored original envelope using the exact canonicalization implementation, verify all rows, and stop migration on malformed/ambiguous legacy content. Do not invent a fallback fingerprint or silently mark old rows trusted. If the actual database is empty, the service owner may choose a clean baseline migration instead.

## 4. Conflict quarantine persistence

A conflicting delivery cannot be inserted into `inbox_events` under the already-used primary key without replacing or corrupting the original event record. Record it in a separate service-owned table, logically named `inbox_event_conflicts`.

Minimum logical fields:

| Column | PostgreSQL type | Constraint / meaning |
|---|---|---|
| `conflict_id` | `uuid` | PK |
| `event_id` | `uuid` | NOT NULL; claimed event identity |
| `existing_fingerprint_version` | `smallint` | NOT NULL |
| `existing_fingerprint` | `bytea` | NOT NULL; digest from canonical inbox row |
| `incoming_fingerprint_version` | `smallint` | NOT NULL |
| `incoming_fingerprint` | `bytea` | NOT NULL |
| `incoming_envelope` | `jsonb` | NOT NULL; validated/sanitized conflicting envelope |
| `observed_exchange` | `varchar(160)` | NOT NULL; broker delivery metadata |
| `observed_routing_key` | `varchar(255)` | NOT NULL; broker delivery metadata |
| `reason_code` | `varchar(100)` | NOT NULL; sanitized reason |
| `first_seen_at` | `timestamptz` | NOT NULL |
| `last_seen_at` | `timestamptz` | NOT NULL |
| `occurrence_count` | `bigint` | NOT NULL; positive |
| `status` | `varchar(20)` | NOT NULL; e.g. OPEN, REVIEWED, RESOLVED |
| `reviewed_at` | `timestamptz` | NULL |
| `review_reference` | `varchar(160)` | NULL; controlled incident/ticket reference |

Use a uniqueness key on `(event_id, incoming_fingerprint_version, incoming_fingerprint)` so repeated delivery of the same conflicting variant increments occurrence metadata rather than creating unbounded duplicate rows. Store the incoming envelope only after schema validation and apply the approved payload minimisation/retention policy. Do not store secrets or credentials in event payloads; reject such schemas/data.

The original `inbox_events` record is immutable with respect to event identity/fingerprint. Conflict handling must never replace its producer, type, version, correlation ID, envelope or fingerprint.

## 5. Transaction and concurrency algorithm

For each validated delivery:

1. Validate broker route and producer assertion according to R-03 before any business processing.
2. Validate event schema and compute fingerprint version 1.
3. Begin the consumer's local database transaction.
4. Attempt to insert the inbox row with `event_id`, immutable fields and fingerprint, using the unique primary key to serialize competing deliveries.
5. If insert succeeds, apply the domain transition, insert resulting outbox events, mark inbox outcome and commit as one local transaction. Only then acknowledge the broker.
6. If insert conflicts on `event_id`, read the existing committed row in a fresh statement under the selected PostgreSQL isolation level and compare fingerprint version and digest.
7. If fingerprints match and the existing inbox outcome is durably complete, do not reapply effects; commit any duplicate-observation bookkeeping if adopted, then acknowledge.
8. If fingerprints differ, insert/update `inbox_event_conflicts` and a sanitized security/operations signal in the same local transaction; commit the quarantine record; do not apply domain effects; acknowledge only after durable quarantine commit.
9. If the inbox row is not yet visible because another transaction is still resolving the unique-key conflict, allow PostgreSQL's unique-key serialization to complete, then re-read and compare. Never assume a conflict means identical content.
10. If the database is unavailable, the transaction fails, or quarantine persistence fails, do not acknowledge; use broker retry policy.

Do not hold the DB transaction open while calling another service, sending email or performing network I/O. Cross-service workflows remain outbox/inbox Saga steps with independent local transactions.

## 6. Security and operational handling

- Treat a conflicting event ID as a high-severity integrity/security signal, not ordinary duplicate noise.
- Emit a structured alert with service, event ID, expected/incoming fingerprint versions, route, reason code, correlation ID and trace ID where available. Do not log full sensitive payloads, access tokens, secrets or raw credentials.
- Do not include raw untrusted envelope strings in logs or metric labels.
- Alert on first conflict; aggregate repeated identical conflicting variants using the quarantine occurrence count.
- Quarantine is durable and auditable. Redrive requires authorized review; never automatically redrive a conflicting event as if it were a normal retry.
- Keep conflict record retention and payload retention aligned with an explicitly approved data-retention policy; exact periods remain open.
- A conflict involving the same producer assertion but different payload is still a conflict. A conflict involving a different producer assertion is both an R-03 producer inconsistency and an R-04 event-ID conflict.
- Fingerprint equality does not bypass R-03 trusted route checks or domain transition validation.

## 7. Required tests

Run executable integration tests against PostgreSQL 17.12 and RabbitMQ 4.4.x (or the approved pinned deployment equivalents):

1. First delivery inserts inbox row and applies domain/outbox effects exactly once.
2. Same event ID and same immutable envelope redelivered: no second domain mutation or outbox event; delivery acknowledged after durable completion.
3. Same event ID with reordered JSON object keys and equivalent canonical content: same fingerprint and duplicate handling.
4. Same event ID with changed payload: conflict row created; original inbox unchanged; no second domain effect.
5. Same event ID with changed event type, version, aggregate ID, correlation ID or occurredAt: conflict quarantined.
6. Same event ID with changed producer assertion: conflict quarantined; R-03 route trust check also enforced.
7. Same event ID with same payload but different transport delivery metadata: treated as legitimate duplicate.
8. Concurrent identical deliveries: one domain transition/outbox effect; other delivery resolves as duplicate.
9. Concurrent different-content deliveries sharing one event ID: one may win initial insert; the other is durably quarantined; no second effect.
10. Database rollback during initial processing: no committed inbox/domain/outbox partial state; broker redelivery can process.
11. Quarantine insert/update failure: no broker acknowledgement; retry occurs.
12. Unsupported fingerprint version, malformed JSON, duplicate JSON keys or invalid canonicalization input: reject/quarantine under the defined validation policy; no business mutation.
13. Fingerprint implementation passes RFC 8785 vectors and cross-language golden fixtures.
14. Migration/backfill test covers existing inbox rows or proves the new clean baseline contains no legacy rows.

Mocks alone do not prove uniqueness/concurrency behavior. Include real PostgreSQL tests with controlled concurrent transactions.

## 8. Ownership and open decisions

| Item | Owner | Status |
|---|---|---|
| Event ID + immutable-content fingerprint comparison | Product/security architecture | Proposed in this refinement |
| RFC 8785 library/version and schema canonicalization details | Messaging/platform owner | Pending |
| Inbox schema migration and conflict table | Identity/Workspace service owners | Pending |
| PostgreSQL concurrency and rollback tests | Identity/Workspace service owners | Pending |
| Alert severity, routing and operational runbook | Operations/security owner | Pending |
| Quarantine payload minimisation and retention | Data governance/security owner | Pending |
| Existing inbox row backfill strategy | Service owners after baseline inspection | Pending |

**Exit condition for R-04:** approve the fingerprint and conflict policy; service owners verify the canonicalization library and database strategy; executable PostgreSQL concurrency/failure tests demonstrate same-event idempotency and conflicting-event quarantine.

This document is a logical contract only. It does not claim that inbox schema migrations, fingerprints, conflict tables, consumers, alerts or runtime handling have been implemented.

## 9. References

- docs/architecture/WP-04-DATABASE-CONTRACTS.md — §2.5 outbox and §2.6 inbox.
- docs/architecture/EVENT-PRODUCER-AUTHENTICATION.md — R-03 producer authentication and trusted route.
- docs/architecture/IDENTITY-LIFECYCLE-STATE-MATRIX.md — activation invariants.
- docs/architecture/PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md — R-04 finding.
