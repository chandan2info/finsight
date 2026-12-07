# Event Producer Authentication and Authorization Contract

**Status:** Product-owner approved 6 December 2026; messaging/security owner validation and broker integration evidence pending  
**Date:** 6 December 2026  
**Scope:** RabbitMQ publisher authentication, exchange/routing authorization, consumer trust and event-envelope producer validation  
**Applies to:** Identity Service, Workspace Service and future FinSight event producers

> This is a logical security contract, not a deployed RabbitMQ configuration or proof of broker ACL enforcement. Final permissions and authentication mechanisms must be tested against the selected RabbitMQ 4.4.x deployment and its enabled plugins.

## 1. Security decision

The event envelope's `producer` field is **not an authentication credential**. It is an assertion made by the publisher and may be used for consistency checks and audit context only after the broker route has established which service is authorized to publish that event family.

The trust model has four layers:

1. **Publisher authentication:** RabbitMQ authenticates each service connection using a unique service identity. TLS protects the connection; client-certificate authentication may be used where the deployment selects it.
2. **Broker authorization:** RabbitMQ permissions restrict which exchange a service may publish to and which queues it may consume from. Where a shared topic exchange is used, topic permissions or an equivalent broker-enforced routing-key restriction must limit the allowed routing-key namespace.
3. **Topology-controlled routing:** exchange declarations, bindings, queues and permissions are provisioned by platform operations/IaC, not dynamically by application service credentials.
4. **Consumer validation:** the consumer validates the expected exchange/routing key, event type/version, schema and envelope producer assertion. It does not treat the JSON producer value as proof of identity.

The broker is a trusted security boundary in this design. Standard AMQP deliveries do not provide the consumer with a cryptographically trustworthy identity of the original publisher's authenticated connection. A consumer must not pretend it can inspect the publisher's RabbitMQ username from an ordinary delivered message.

## 2. Service identity and credential rules

- Each deployable service has a distinct RabbitMQ principal and secret/certificate. Never share a publisher credential between Identity, Workspace, Notification or other services.
- Use non-default credentials; disable or remove the default guest account in non-local deployments.
- Credentials are supplied through the deployment secret manager or mounted secret mechanism, never committed to Git, embedded in images, placed in application configuration files or logged.
- Use TLS for broker connections in deployed environments. Validate broker certificate chains and hostnames. Client certificates may be selected as an additional service-authentication mechanism; if used, map each certificate identity to exactly one service principal and define renewal/revocation.
- Rotate credentials/certificates with an overlap procedure that does not require sharing credentials across services. Revoke compromised identities promptly.
- Local development may use isolated per-service credentials and a local-only broker configuration; it must not weaken the production policy or reuse production secrets.

## 3. Exchange, queue and routing authorization

The existing logical topology includes durable topic exchanges `identity.events` and `workspace.events`, versioned routing keys and independent durable consumer queues. Preserve those ownership boundaries.

### 3.1 Publisher permissions

- Identity Service may publish only Identity-owned event types through `identity.events`.
- Workspace Service may publish only Workspace-owned event types through `workspace.events`.
- A service must not be able to publish to another service's exchange.
- A service publisher principal must not have queue-read permissions unless that same service has a separately approved consumer role.
- Application service principals must not have permission to create/delete exchanges, queues or bindings in deployed environments. Platform topology provisioning owns those operations.
- Restrict routing-key namespaces using RabbitMQ topic permissions (or an equivalently enforceable topology design). Exchange-level write permission alone may allow a publisher to choose arbitrary routing keys on that exchange; do not claim event-type-level isolation unless the broker actually enforces it.
- If the selected RabbitMQ deployment cannot enforce the required routing-key restriction with its enabled plugins/configuration, use separate narrowly scoped exchanges or another broker-enforced topology boundary. Do not rely solely on application conventions.

### 3.2 Consumer permissions

- Each consumer receives read permission only for its own named queue(s).
- Consumers do not receive broad access to all service queues or management APIs.
- Queue bindings are created by platform-controlled topology configuration and connect only approved exchange/routing-key combinations.
- Consumers must reject/quarantine an event whose actual delivery exchange/routing key does not match the event type/version contract expected by that queue.
- Publisher credentials and consumer credentials may be separated into distinct principals even when they belong to the same service, if deployment operations can support that separation.

### 3.3 Management plane

- Broker management/API credentials are separate from application credentials and held only by authorized platform operators/automation.
- Application services do not receive administrator, configure-all or broad management permissions.
- Changes to exchanges, queues, bindings, policies, users, permissions and topic permissions are version-controlled, reviewed and audited.

## 4. Consumer trust and envelope validation

For every delivery, the consumer must:

1. Receive the message only through a queue whose binding and permissions are provisioned by the trusted platform topology.
2. Validate the actual exchange and routing key from the AMQP delivery metadata against the consumer's allowlisted event contract.
3. Parse and validate the versioned envelope and payload schema.
4. Verify that the envelope's `producer` value is the expected service identifier for that exchange/routing key/event type. This is a consistency check, not publisher authentication.
5. Validate event ID, correlation ID, event type/version, aggregate identity and workflow-specific invariants.
6. Apply domain-specific authorization/transition checks. For example, Identity activates a user only for an allowed Workspace completion event matching the user's current provisioning workflow.
7. Persist inbox + domain state + any resulting outbox event in one local transaction; acknowledge only after commit.
8. Quarantine and alert on a producer assertion mismatch, unexpected exchange/routing key, unsupported event type/version or malformed envelope. Do not activate or mutate business state.

The consumer must not accept a producer identity from an arbitrary application HTTP header, user-controlled JSON property or untrusted message header as an authentication source.

## 5. Message signing and deployment trust boundary

For the initial broker-trusted deployment, unique service credentials, TLS, broker-enforced exchange/routing permissions, protected topology and consumer validation are the baseline.

A separate application-level digital signature on every event is **not automatically required** when:
- the broker is within the trusted platform security boundary;
- only authenticated, authorized service principals can publish to the relevant exchange/routing namespace;
- broker administration and credential custody are appropriately restricted; and
- messages are delivered to consumers through protected broker queues.

A signed event envelope or equivalent end-to-end workload identity becomes a required design consideration if messages cross an untrusted broker/federation boundary, are relayed through infrastructure where publisher identity is not preserved, or the threat model requires protection against a compromised broker administrator. If that deployment is selected, specify signature algorithm, key custody/rotation, canonical signed bytes, key ID, verification policy, replay behavior and failure/quarantine handling in a separate security decision. Do not invent a signature field or algorithm in the current event schema without that review.

## 6. Threat cases and required behavior

| Threat / test | Required behavior |
|---|---|
| Unauthenticated publisher attempts to connect | Broker rejects connection |
| Service principal attempts to publish to another service's exchange | Broker rejects publish |
| Service principal attempts an unauthorized routing key on its own exchange | Broker rejects publish through topic permission or equivalent boundary |
| Application principal attempts to create/delete exchange, queue or binding | Broker rejects management operation |
| Consumer principal attempts to read another service's queue | Broker rejects consume |
| Valid-looking envelope says producer is Workspace, but arrives on an unauthorized exchange/route | Consumer quarantines; no domain mutation |
| Envelope producer does not match the expected producer for the trusted route | Consumer quarantines and alerts |
| Correct route but invalid event type/version/schema | Consumer quarantines; no domain mutation |
| Message is redelivered after consumer commit | Inbox idempotency prevents duplicate domain effects |
| Broker credential is compromised | Revoke/rotate principal; investigate permitted exchanges/routes and audit history |
| Broker administrator or broker itself is compromised | Treat as trust-boundary compromise; broker ACL alone is insufficient; invoke incident response and reassess end-to-end signatures/workload attestation |

## 7. Acceptance tests and evidence

Before production implementation is accepted, provide evidence for:

1. Separate Identity and Workspace service principals exist and cannot authenticate with each other's credentials.
2. Identity can publish only approved Identity event routing keys; Workspace can publish only approved Workspace event routing keys.
3. Cross-exchange and unauthorized routing-key publish attempts are rejected by the broker.
4. Application principals cannot create/delete topology or access management endpoints.
5. Consumer principals can read only their own queues.
6. TLS certificate validation is enabled and invalid/untrusted broker certificates fail closed in deployed configuration.
7. Wrong exchange, routing key, event type or envelope producer assertion is quarantined without activating a user.
8. A publisher cannot spoof Workspace completion by publishing a JSON envelope with a forged producer field through its own unauthorized identity.
9. Duplicate delivery remains idempotent through inbox constraints.
10. Credential rotation and revocation are tested and documented.
11. Effective broker permissions and topology are inspected in CI/integration tests or deployment verification; configuration files alone are not sufficient evidence.

Tests must run against the selected RabbitMQ 4.4.x image/configuration with the actual permission plugins enabled. Mock-only tests do not prove broker authorization.

## 8. Ownership and open decisions

| Decision / work | Owner | Status |
|---|---|---|
| Envelope producer field is assertion, not authentication | Product/security architecture | Proposed in this refinement |
| Unique per-service broker principals | Messaging/platform owner | Pending approval and deployment design |
| TLS and certificate/credential rotation | Security/platform owner | Pending |
| Topic permission plugin or alternative routing-key boundary | Messaging/platform owner | Must be validated against selected broker image |
| Topology provisioning and management-plane separation | Platform/operations owner | Pending |
| Consumer route + envelope consistency checks | Identity/Workspace service owners | Pending |
| End-to-end signatures for untrusted broker/federation | Security owner | Conditional threat-model decision |
| Broker permission integration tests | Messaging/platform owner | Not implemented |

**Exit condition for R-03:** approve the trust model and selected broker enforcement mechanism; messaging/security owners verify effective permissions and TLS/certificate policy; Identity/Workspace owners approve consumer validation; negative integration tests prove that forged publisher claims cannot activate or mutate business state.

This document does not claim that broker users, ACLs, topic permissions, TLS configuration, signatures or runtime consumers have been implemented.

## 9. References

- docs/architecture/PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md — R-03.
- docs/architecture/WP-04-DATABASE-CONTRACTS.md — inbox/outbox persistence contracts.
- docs/architecture/PHASE-2-IDENTITY-WORKSPACE-IMPLEMENTATION-PLAN.md — if present, approved provisioning and messaging lifecycle.
- docs/architecture/PHASE-2-IDENTITY-WORKSPACE-SECURITY-DECISIONS.md — SEC-15 audit and security baseline.
