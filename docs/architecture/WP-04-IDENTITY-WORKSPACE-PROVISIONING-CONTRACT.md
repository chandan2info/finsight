# WP-04 — Identity–Workspace Provisioning Contract

**Status:** Approved contract direction; implementation not started  
**Decision:** Event-driven completion using `PersonalWorkspaceProvisioned.v1`  
**Scope:** First-time Personal workspace provisioning after mandatory email verification

## 1. Goals and invariants

1. Identity owns user identity, credentials, verification state, and activation state.
2. Workspace owns workspace records, memberships, roles, and provisioning.
3. Neither service reads or writes the other service's database.
4. Email verification is necessary but not sufficient for login.
5. A user is eligible for login only after Identity has recorded both successful email verification and successful Personal workspace provisioning.
6. The first successful provisioning creates exactly one Personal workspace and exactly one OWNER membership for the registering user.
7. All cross-service delivery is asynchronous and at-least-once; consumers must be idempotent.
8. Events contain identifiers and workflow metadata only, never passwords, verification tokens, access tokens, refresh tokens, or raw financial data.

## 2. Approved lifecycle

| Actor | Action | Identity user state |
|---|---|---|
| Identity | Registration persists user and verification challenge | `PENDING_VERIFICATION` |
| Identity | Verification token validated and consumed; user enters `PENDING_SETUP` | `PENDING_SETUP` |
| User | Submits post-verification setup details: country, preferred base currency and workspace display name | `PENDING_SETUP` |
| Identity | Validates and persists setup details, records the provisioning workflow, and writes `UserEmailVerified.v1` to outbox in one local transaction | `PENDING_SETUP` |
| Workspace | Consumes the event and provisions Personal workspace + OWNER membership using the supplied setup details in one local transaction | `PENDING_SETUP` |
| Workspace | Writes `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1` to its outbox in that same transaction | `PENDING_SETUP` |
| Identity | Consumes provisioning completion event and atomically records workspace provisioning completion and activates eligible user | `ACTIVE` |
| Identity | Login checks state and issues tokens only for `ACTIVE` user | `ACTIVE` |

Email verification and workspace setup are separate steps. Successful verification moves the user to `PENDING_SETUP` and presents the setup form; it does not publish the provisioning event. Only after the user submits valid setup details does Identity atomically persist them and enqueue `UserEmailVerified.v1`. Provisioning completion remains asynchronous. The setup-status continuation token is issued for the provisioning wait and grants no authenticated application access.

## 3. Event responsibilities

### 3.1 `UserEmailVerified.v1` — Identity → Workspace

Trigger: the user has verified their email, submitted valid post-verification setup details, and Identity commits the provisioning request and outbox event.

Required meaning: the user has verified control of the email address and explicitly supplied the workspace country, preferred base currency and display name needed for Personal workspace provisioning.

Required payload fields: `userId`, `verificationId`, `verifiedAt`, `provisioningId`, `countryCode`, `baseCurrency`, and `workspaceDisplayName`. Defaults are `IN`, `INR`, and `Personal`; country and currency are visibly editable. Identity validates ISO country and currency codes. Workspace persists the selected values; the base currency must never overwrite an account's actual currency.

Workspace must not use `UserRegistered.v1` as the provisioning trigger. That event retains registration semantics.

### 3.2 `WorkspaceCreated.v1` — Workspace → downstream consumers

Trigger: Workspace and its initial OWNER membership have been committed.

Purpose: notify downstream services such as Account and Analytics that a workspace exists. This event is not the Identity activation acknowledgement.

### 3.3 `PersonalWorkspaceProvisioned.v1` — Workspace → Identity

Trigger: Workspace and OWNER membership are committed and the provisioning operation is complete.

Identity treats this event as the authoritative completion acknowledgement. It must validate event identity, version, user reference, workspace type, and provisioning correlation before activation.

## 4. Event envelope

All events use the shared envelope:

| Field | Type | Requirement |
|---|---|---|
| `eventId` | UUID | Required; globally unique event identity |
| `eventType` | string | Required; exact versioned event name |
| `eventVersion` | integer | Required; currently 1 |
| `occurredAt` | RFC 3339 UTC timestamp | Required |
| `producer` | string | Required service identifier |
| `correlationId` | UUID | Required; same provisioning workflow correlation |
| `aggregateId` | UUID | Required; user ID for verification event, workspace ID for workspace events |
| `payload` | object | Required; event-specific schema |

The shared machine-readable envelope contract is `contracts/events/common/event-envelope.v1.schema.json` (JSON Schema Draft 2020-12). Event-specific payload schemas remain under `contracts/events/identity-workspace-provisioning/`. The post-verification setup/status API proposal is `contracts/openapi/identity-wp04-setup.yaml` (OpenAPI 3.1). Producers and consumers must validate both the envelope and the event-specific payload. Validators must enable format assertions for `uuid` and `date-time`; merely recognising the format keyword is insufficient. The schema requires exactly the eight fields above and rejects undeclared envelope properties. The `eventType` version suffix and positive integer `eventVersion` must agree. Broker-specific headers, routing keys, exchange topology, and serialization framing remain separate infrastructure metadata and must be pinned in messaging configuration before production.

## 5. Idempotency and persistence

### Identity verification and provisioning-request producer
- Consume the email verification token once and transition the user to `PENDING_SETUP`; do not publish the provisioning event at this stage.
- Present the post-verification setup form. Validate country and currency against supported ISO code sets and validate the workspace display name.
- In one Identity DB transaction after setup submission: persist the selected setup values and provisioning identity, then insert `UserEmailVerified.v1` into the Identity outbox.
- Enforce one provisioning workflow per user. Repeated setup submissions must be idempotent and must not create a second provisioning request with conflicting values.

### Workspace consumer
- Persist consumed event IDs in a Workspace inbox with a unique constraint.
- In one Workspace DB transaction: claim/process the inbox event, create or retrieve the unique Personal workspace for the external Identity user ID, create or retrieve the OWNER membership, and insert the outgoing events into the Workspace outbox.
- Enforce a unique business key for one initial Personal workspace per Identity user. The user ID is an external reference; do not add a cross-database foreign key.
- If the event is redelivered, return the prior result and do not create another workspace, membership, or completion event.
- A failed transaction must leave no partial workspace, membership, inbox completion, or outbox event.

### Identity consumer
- Persist consumed event IDs in an Identity inbox with a unique constraint.
- In one Identity DB transaction: validate the user is in `PENDING_SETUP` (or already active with the same provisioning identity), record the provisioned workspace reference, mark provisioning complete, activate the user, and mark the inbox message processed.
- A duplicate completion event for the same user/workspace is a successful no-op.
- A completion event that conflicts with a previously recorded workspace ID, has an unsupported workspace type, or refers to an unknown user is quarantined for investigation; it must not activate the user.
- Identity stores the workspace ID as an external reference; no cross-service FK.

## 6. Retry, dead-letter, and recovery

- Broker delivery is at-least-once. Acknowledgement occurs only after the local transaction commits.
- Transient database, broker, or downstream failures use bounded exponential backoff with jitter; exact attempt counts, delay ceilings, and retention are operational configuration to be decided in the messaging ADR.
- After retry exhaustion, route the message to a dead-letter queue and alert operators. Do not silently discard.
- Redrive must preserve the original `eventId` and `correlationId`; inbox idempotency makes replay safe.
- Outbox dispatch is retried until broker acknowledgement; publishing must not be coupled to the request thread.
- Provide an operator-visible reconciliation path for users stuck in `PENDING_SETUP`: inspect outbox/inbox state, workspace uniqueness key, and completion event delivery. Reconciliation must be audited and must not bypass the normal idempotent provisioning path.
- No automatic deletion/compensation of an already-created workspace is performed merely because Identity activation delivery is delayed.

## 7. Security and trust

- Broker access is service-authenticated and least-privilege. Workspace may consume the verification event; Identity may consume the completion event; downstream consumers receive only the workspace event they require.
- Validate producer identity and event schema before processing.
- Do not accept user-supplied workspace IDs as proof of membership or authorisation.
- Do not place email address, password, verification token, JWT, refresh token, or financial data in these event payloads.
- Avoid exposing whether an email is registered through registration, verification, resend, or setup-status responses.
- Audit state transitions and operator redrive/reconciliation actions without logging secrets.

## 8. User status and login rules

Identity states for this flow:
- `PENDING_VERIFICATION`: email not verified; login denied.
- `PENDING_SETUP`: email verified; Personal workspace provisioning incomplete; login denied.
- `ACTIVE`: email verified and Personal workspace provisioning acknowledged; login may proceed subject to normal credential and security checks.

Only Identity may transition the user to `ACTIVE`. Workspace never writes Identity state. Token issuance is forbidden for all states other than `ACTIVE`.

## 9. Acceptance criteria

1. Registration creates a `PENDING_VERIFICATION` user and does not create a workspace.
2. Invalid, expired, or reused verification tokens do not start provisioning.
3. Successful email verification changes the user to `PENDING_SETUP` but does not publish `UserEmailVerified.v1` or create a workspace.
4. The post-verification setup form presents editable `IN`, `INR`, and `Personal` defaults.
5. Valid setup submission persists country, preferred base currency, workspace display name and provisioning identity, and writes one `UserEmailVerified.v1` outbox record atomically.
6. Workspace provisions one Personal workspace and one OWNER membership using the event's setup values.
7. Workspace writes `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1` only after the workspace and membership transaction commits.
8. Duplicate verification events do not duplicate workspace or membership.
9. Duplicate completion events do not cause invalid transitions or duplicate activation side effects.
10. Identity remains `PENDING_SETUP` until the completion event is consumed and committed.
11. Login and token issuance are denied in `PENDING_VERIFICATION` and `PENDING_SETUP`.
12. Transient failures retry; exhausted messages are dead-lettered and observable.
13. Redrive preserves event identity and is safe.
14. Tests prove no cross-service database access and no cross-database foreign keys are required.

## 10. Contract boundaries still to decide before production

- Exact broker exchange, queue, routing-key, retry and DLQ names/policies.
- Retry counts, backoff, DLQ retention and alert thresholds.
- Shared event-envelope JSON Schema and schema registry/compatibility policy.
- Exact continuation-token TTL in the setup-status API security contract.
- Final supported country/currency code sets and workspace display-name character policy.
- Whether the proposed verification response-body delivery of the continuation token is acceptable after security review; the setup and status operations use the `X-Setup-Continuation` header.
- Operational reconciliation permissions, audit detail, and support tooling.

These are not silently defaulted by this contract. Resolve them in the relevant messaging, API, and product decisions before production implementation.

## 11. Implementation boundary

This document and its JSON schemas define WP-04 documentation contracts only. No production service code, database migration, broker topology, deployment, or live registration flow is implemented by this change.
