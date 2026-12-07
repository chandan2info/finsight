# FinSight Phase 2 — Identity and Workspace Contract Gate Matrix

**Status:** Planning and review preparation only — no Phase 2 production implementation authorised  
**Date:** 4 December 2026  
**Applies to:** Phase 2 Identity Service and Workspace Service, including WP-04 provisioning  
**Governing sources:** Architecture Blueprint v1.2, approved ADRs, WP-04 provisioning contract, six approved WP-04 decisions, WP-04 implementation plan, Phase-wise Development Execution Plan

## 1. Purpose and implementation boundary

This matrix turns the Phase 2 entry requirements into reviewable gates. It is a readiness checklist, not approval to create production services, SQL migrations, broker topology, or frontend journeys.

Phase 2 remains blocked until:
1. Phase 1 foundation has been explicitly accepted by the product owner on 4 December 2026. The acceptance is recorded; it does not imply that Phase 2 contracts or production-readiness checks are complete.
2. Identity and Workspace API, database, security, messaging and operational contracts are reviewed and explicitly approved.
3. Frontend registration, verification, post-verification setup, setup-pending, login and error-state designs are approved.
4. Existing service/build baselines and migration ownership are inspected before executable migrations are authored.

The architecture remains domain-oriented microservices. Identity and Workspace own separate databases and business rules. Cross-service communication uses versioned APIs/events; neither service may access the other's database.

## 2. Gate summary

| Gate | Required evidence | Current assessment | Exit condition |
|---|---|---|---|
| P2-0 Phase 1 foundation | Phase 1 acceptance checklist, clean-checkout evidence, CI and Compose runtime evidence, docs/security conventions | **Accepted by product owner on 4 December 2026.** CI backend, frontend, hygiene and full Compose runtime/restart jobs passed in run 47373997733. Manual setup on the user's macOS host has not been performed and is not represented as verified. | **Complete — explicit product-owner acceptance recorded.** |
| P2-1 API contracts | Reviewed Identity and Workspace OpenAPI operations, schemas, errors, auth, idempotency, pagination/versioning where applicable | **API-01–API-13 and SEC-01–SEC-16 approved by the product owner.** Contract validation is green on the approved API contract head. Actual service-owner review, executable request/response fixtures, negative behavior tests and reconciliation of the legacy setup-only OpenAPI document remain open. | Identity/Workspace service owners review the approved contracts; reconcile or retire the legacy setup-only spec; executable positive/negative contract tests pass. |
| P2-2 Database contracts | Service-owned schemas, constraints, indexes, retention, migration order and rollback/forward-fix policy | WP-04 database contract revision 1.1 reconciles API-01–API-13 and SEC-01–SEC-16; **DB-01–DB-10 approved by the product owner on 5 December 2026**. Repository-level pre-implementation review is recorded in `PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md`; actual Identity/Workspace owner sign-off and P1/P2 refinements remain pending. No service modules, deployed DBs or Flyway baselines exist; this is not executable SQL. | Identity/Workspace service owners review table ownership, transaction semantics, concurrency, refresh recovery, inbox/outbox and retention dependencies; after modules and Flyway baselines exist, ordered migration plan and PostgreSQL migration tests pass |
| P2-3 Security and privacy | Token lifecycle, cookie/CSRF, password policy, abuse controls, email delivery, audit/privacy and recovery decisions | **SEC-01–SEC-16 approved by product owner on 4 December 2026.** Contract aligned to approved password, token, cookie, CSRF, enumeration and audit principles. Numeric rate thresholds, retention periods, deployment origins, refresh concurrency recovery, independent security review and threat-test evidence remain outstanding. | Implement and verify the approved baseline; finalize operational parameters; complete independent security/threat review and all security tests. |
| P2-4 Event and broker operations | Frozen schemas, routing, queue types, retry/DLQ/redrive, retention, alert thresholds, resource sizing and failure tests | WP-04 event lifecycle/topology/retry schedule approved directionally; operational settings and executable tests remain open | RabbitMQ 4.4 integration/failure-injection acceptance passes |
| P2-5 Frontend UX | Approved responsive screens and state transitions for registration through activation | Not yet evidenced as approved | Product owner approves end-to-end UX and accessibility/error-state coverage |
| P2-6 End-to-end readiness | Contract, integration, security, failure-injection and browser E2E test plan | Test scenarios are described across WP-04 docs; executable implementation tests do not yet exist | All critical lifecycle and recovery scenarios pass |

## 3. P2-1 — API contract review

### Draft contract material
- `contracts/openapi/identity-v1.yaml` proposes registration, resend verification, email verification, post-verification setup/status, login, refresh, logout and current Identity profile.
- `contracts/openapi/workspace-v1.yaml` proposes authenticated workspace list and detail reads with caller membership context.
- `contracts/openapi/identity-wp04-setup.yaml` remains the original WP-04 setup-only proposal pending a compatibility/deprecation decision.
- `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-API-CONTRACT-REVIEW.md` records ownership, operation inventory, invariants and all unresolved product/security/API decisions.
- The validator in `validation/contracts/validate_wp04_contracts.py` now validates all three OpenAPI documents. This checks document structure only; it does not prove endpoint behavior or security.
- All new API files are proposals only. No endpoint is implemented or deployed.

### Required review decisions
- [x] Product owner approved registration fields and canonical email normalization/uniqueness behavior (API-01/API-02); implementation library/version and collision preflight remain open.
- [x] Product owner approved generic duplicate-registration, resend and email-enumeration behavior (API-10/SEC-13).
- [x] Product-owner security baseline SEC-01–SEC-16 approved; implement and test the approved 24-hour verification/setup tokens, password policy/Argon2id, 10-minute RS256 access JWT, 7-day idle/30-day absolute rotating refresh token, reuse detection, `__Host-finsight_refresh` cookie and synchronizer-token CSRF.
- [ ] Finalize operational rate-limit thresholds, audit/privacy retention periods, actual CORS origins, refresh concurrency/lost-response recovery, issuer/audience/claims values and key custody/runbooks.
- [ ] Complete independent security review and threat-test evidence.
- [x] Product owner approved RFC 9457 error envelope, status codes/stable error-code approach and registration/setup idempotency requirements (API-08/API-09).
- [x] Product owner approved the minimal Identity profile response fields (API-03).
- [x] Product owner approved Workspace summary/detail fields, PERSONAL/OWNER first-slice representation, not-found policy and cursor pagination (API-04/API-05).
- [x] Product owner approved excluding membership mutation, invitations and role-management APIs from the first slice (API-06).
- [ ] Decide the lifecycle of the original setup-only OpenAPI file after the complete Identity contract is approved.
- [ ] Add request/response fixtures, positive/negative contract tests and compatibility checks.

**Required invariant:** verification transitions `PENDING_VERIFICATION` to `PENDING_SETUP`; it does not itself publish `UserEmailVerified.v1`. Identity writes that event only after validated post-verification setup values are persisted atomically.

## 4. P2-2 — Database and migration gate

### Ownership boundaries
- Identity owns its user, credential, verification, setup-continuation, activation, inbox and outbox records.
- Workspace owns workspace, membership, personal provisioning, inbox and outbox records.
- Each service has its own database credentials and Flyway history.
- Cross-service identifiers are opaque references. No cross-database foreign keys, joins, triggers, shared persistence entities or direct SQL access.
- A shared PostgreSQL cluster does not imply shared application credentials or shared ownership.

### Required review decisions
- [ ] Inspect the actual Identity and Workspace service modules and their existing Flyway baselines before writing SQL.
- [ ] Reconcile the revised WP-04 logical table proposal (revision 1.1) against the approved API/security baseline; inspect actual service modules and Flyway baselines when they are introduced; document any approved delta.
- [x] Product owner approved DB-01 through DB-10 in `WP-04-DATABASE-CONTRACTS.md` on 5 December 2026.
- [ ] Resolve remaining P1/P2 findings in `PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md` and obtain actual Identity/Workspace service-owner review; this repository pre-review is not owner sign-off.
- [x] Product owner approved R-02's single-local-transaction idempotency design on 6 December 2026; see `IDENTITY-IDEMPOTENCY-ATOMICITY.md`.
- [ ] Identity service owner approves the PostgreSQL transaction/isolation implementation, canonical fingerprint/expiry behavior and executable concurrency/failure tests.
- [ ] Finalize column types/nullability/check constraints/unique constraints and indexes after R-01, R-04, R-08, R-09 and R-11 are resolved.
- [x] Draft the complete four-state Identity lifecycle matrix, tuple invariants, logical CHECK predicates and test scenarios in `IDENTITY-LIFECYCLE-STATE-MATRIX.md` (R-01).
- [ ] Identity service owner inspects the real status enum/schema/baseline, maps each existing terminal status explicitly and approves final constraints/tests (R-01).
- [x] Product owner approved R-03 event producer authentication/authorization contract in `EVENT-PRODUCER-AUTHENTICATION.md` on 6 December 2026; messaging/security owner validation and broker integration tests remain pending.
- [x] Product owner approved R-04 event-ID/content conflict detection contract in `INBOX-EVENT-ID-CONFLICT-DETECTION.md` on 6 December 2026; service-owner review and PostgreSQL concurrency tests remain pending.
- [ ] Finalize remaining inbox/outbox routing, retry/quarantine and concurrency semantics (R-05–R-06).
- [ ] Approve retention and deletion rules for verification tokens, continuation tokens, inbox/outbox records and audit records.
- [ ] Define migration ordering, clean-install path, upgrade path, rollback versus forward-fix policy and backup/restore test.
- [ ] Prove service isolation using separate DB users and negative permission tests.
- [ ] Test migrations against PostgreSQL 17.12 from an empty database and from the supported prior baseline.

**Important:** `docs/architecture/WP-04-DATABASE-CONTRACTS.md` is a logical contract proposal, not executable Flyway SQL or proof that the databases/tables exist.

### Database-contract revision 1.1 and architecture pre-review — 5 December 2026

- Product owner approved DB-01–DB-10 exactly as proposed. The approved logical baseline is recorded in `WP-04-DATABASE-CONTRACTS.md`.
- Repository-level pre-implementation findings R-01–R-11 are recorded in `PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md`. These cover state constraints, idempotency atomicity, event trust and duplicate detection, publisher routing, retry/quarantine durability, refresh concurrency, continuation-token binding, membership lifecycle, notification delivery and canonicalization.
- This is not actual Identity/Workspace service-owner sign-off. Resolve P1 findings and obtain accountable owner reviews before implementation. API-11 grace/key lifecycle and operational retention remain open.
- Backend remains parent-only: there are no Identity/Workspace service modules, deployed DBs or Flyway histories to inspect. No executable SQL or migrations were created.

## 5. P2-3 — Security and privacy gate

The following principles are already part of the approved direction: mandatory email verification; no login or normal token issuance before `ACTIVE`; short-lived JWT access token; rotating opaque refresh token in Secure, HttpOnly cookies; Angular keeps access tokens in memory; setup-continuation tokens are opaque, scoped, hash-only at rest and never grant application access; server-side workspace authorization; no secrets or tokens in logs.

Resolve and approve these remaining items before implementation:

- [ ] Exact setup-continuation token TTL, expiry response, rotation/revocation and secure delivery/storage mechanism.
- [ ] Email verification token TTL, resend throttling, invalidation and email-delivery failure/recovery policy.
- [ ] Password hashing algorithm/parameters, password policy, credential reset and account recovery.
- [ ] Access-token TTL, signing-key management/rotation, issuer/audience/claims and key compromise response.
- [ ] Refresh-token rotation, reuse detection, family revocation, cookie attributes and logout/session revocation semantics.
- [ ] CSRF strategy for cookie-authenticated endpoints; CORS and browser-origin policy.
- [ ] Rate limits and abuse controls for registration, verification, setup, login and status polling.
- [ ] Email enumeration resistance and consistent error/timing behaviour.
- [ ] Audit event content, access, retention and redaction rules.
- [ ] Threat model covering account takeover, token theft/replay, event spoofing, privilege escalation, tenant/workspace IDOR and broker compromise.
- [ ] Privacy review for IP/device signals, logs, telemetry, support diagnostics and deletion requests.

Do not invent token TTLs, password parameters, retention periods or SLOs in code. Record explicit decisions and security-test evidence first.

## 6. P2-4 — Event-driven provisioning and operations gate

### Approved lifecycle — preserve exactly
1. Registration creates Identity user in `PENDING_VERIFICATION`.
2. Successful email verification consumes the challenge and moves the user to `PENDING_SETUP`.
3. User submits country, preferred base currency and workspace display name in the post-verification setup step. Defaults are editable `IN`, `INR`, and `Personal`.
4. Identity validates and persists setup values and inserts `UserEmailVerified.v1` in the same local transaction.
5. Workspace consumes the event idempotently and atomically creates one Personal workspace, one OWNER membership, `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1`.
6. Identity consumes the completion event idempotently and activates the user only after validating producer, event version, user, workspace type and provisioning correlation.
7. Normal login/token issuance is allowed only for `ACTIVE`.

### Already approved direction
- Versioned shared JSON event envelope; schema validation at producer/consumer boundaries.
- Durable topic exchanges `identity.events` and `workspace.events`.
- Versioned routing keys and one independent durable queue per consumer.
- Persistent messages, publisher confirms and manual acknowledgements only after local DB commit.
- Quorum queues for critical workflow queues subject to resource validation.
- Consumer-specific retry queues and DLQs; audited redrive preserves original event and correlation IDs.
- Five delayed transient retries: approximately 5s, 30s, 2m, 10m and 30m; invalid schema, unsupported version, untrusted producer, unknown user or conflicting identity is quarantined immediately.

### Still required
- [ ] Pin and verify RabbitMQ 4.4 image/version and quorum queue resource sizing.
- [ ] Set outbox and DLQ retention, alert thresholds and operator ownership.
- [ ] Define redrive authorization, audit and runbook.
- [ ] Prove publisher-confirm handling and dispatcher crash windows.
- [ ] Prove duplicate delivery, consumer crash before/after commit, broker restart and retry routing.
- [ ] Prove malformed/unsupported/untrusted events are quarantined and cannot activate a user.
- [ ] Prove no message loss and no duplicate Personal workspace/OWNER membership.
- [ ] Prove stuck `PENDING_SETUP` detection and safe reconciliation.
- [ ] Validate event schemas and compatibility rules in CI with format assertions enabled.

## 7. P2-5 — Frontend UX and accessibility gate

Obtain approved responsive designs and state specifications for:

- [ ] Registration form and submission/loading/error states.
- [ ] Email verification success, invalid, expired and resend states.
- [ ] Post-verification setup form with editable country/currency defaults and workspace display name.
- [ ] Provisioning-pending page with 2s → 5s → 10s polling, maximum 2 minutes, timeout and safe retry.
- [ ] Ready state that transitions the user to normal login; no authenticated application shell before `ACTIVE`.
- [ ] Login, invalid credentials, locked/disabled user, expired session and logout.
- [ ] Workspace unavailable, network/backend unavailable and retry states.
- [ ] Mobile, tablet and desktop layouts; keyboard navigation, focus order, screen-reader labels, contrast and accessible validation.
- [ ] Content copy that does not reveal whether an email address is registered.

The UX must reflect the backend state machine and must not imply that email verification alone activates the account.

## 8. P2-6 — Test and release acceptance

Minimum lifecycle tests:
- [ ] Registration creates `PENDING_VERIFICATION` and no provisioning event.
- [ ] Verification moves to `PENDING_SETUP`; no provisioning event is written.
- [ ] Valid setup persists selected values and exactly one outbox event atomically.
- [ ] Repeated identical setup submission is idempotent; conflicting submission is rejected.
- [ ] Workspace provisions exactly one Personal workspace and OWNER membership under duplicate delivery.
- [ ] Identity remains `PENDING_SETUP` until valid completion event is committed.
- [ ] Login and normal token issuance are rejected before `ACTIVE`.
- [ ] Valid completion activates the user once; wrong producer/version/user/workspace/provisioning correlation cannot activate.
- [ ] Outbox/inbox crash windows, retries, DLQ and audited redrive pass.
- [ ] Workspace isolation, role checks and cross-service database denial pass.
- [ ] Token expiry/replay/revocation, CSRF, rate limits and email enumeration tests pass.
- [ ] Browser E2E covers registration → verification → setup → pending → ready → login → Personal workspace.
- [ ] Logs, traces and audit records contain correlation context but no credentials, tokens or sensitive financial data.

Release requires all critical tests green, documented operational runbooks, reviewed migrations, and product-owner approval. CI green alone is not production-readiness approval.

## 9. Execution sequence after gates

1. **Complete:** product-owner Phase 1 acceptance recorded on 4 December 2026.
2. Review and approve complete Identity/Workspace OpenAPI contracts.
3. Review and approve database contracts and ordered migrations against real service baselines.
4. Approve security/privacy decisions and threat model.
5. Freeze event schemas and broker operational configuration.
6. Approve UX prototypes and state/error specifications.
7. Implement Identity and Workspace independently, each with its own persistence and tests.
8. Integrate event-driven provisioning and gateway only after service-local contracts pass.
9. Run full failure-injection, security and browser E2E acceptance.
10. Release only after the Phase 2 exit criteria in the approved execution plan are met.

## 10. Current evidence and explicit non-claims

- Phase 1 CI run `47373997733` passed backend, frontend, hygiene and Docker Compose infrastructure jobs, including PostgreSQL/RabbitMQ readiness, named volumes and restart recovery.
- The product owner explicitly accepted Phase 1 on 4 December 2026. CI run 47373997733 passed backend, frontend, hygiene and Compose runtime/restart checks. Manual macOS setup was not performed in this session and is not claimed. Phase 2 remains gated by its own API, database, security, messaging, UX and executable test contracts.
- WP-04 lifecycle and six implementation decisions are approved; detailed API and database proposals remain subject to review as described above.
- No production Identity/Workspace service implementation, production migration, or live WP-04 workflow is claimed by this matrix.


## 5. Security decision pack — 4 December 2026

- Added `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-SECURITY-DECISIONS.md` with proposed SEC-01 through SEC-16 recommendations and an explicit approval checklist.
- Proposed values include 15-character minimum password for password-only authentication, Argon2id hashing (OWASP minimum as floor), 24-hour email-verification/setup-continuation credentials, 10-minute access JWT, opaque rotating refresh credential with 7-day idle/30-day absolute lifetime, refresh-family reuse detection, and secure cookie + synchronizer-token CSRF protection.
- Password policy references NIST SP 800-63B-4; session, CSRF, JWT and password-storage recommendations reference OWASP Cheat Sheet Series.
- The cookie proposal recommends `__Host-finsight_refresh` with Path=/ and no Domain. It is a recommendation only and is not yet reflected in OpenAPI.
- **No security decision is approved by this document.** SEC-01–SEC-16 require explicit product-owner/security approval. The API contracts remain proposals and production implementation remains blocked.
- Latest verified head at time of this entry: `96615406eb7dd348e63a645f545466af064d2f15` (security decision pack commit). The immediately preceding Platform Foundation CI run `47386654085` completed with backend, frontend, hygiene and infrastructure all successful on the prior head `7d31485198a25d0db4d19944a4c226a1c39fd7c4`; new commit CI must be checked separately.


## 11. Product-owner API decision approval — 5 December 2026

- API-01 through API-13 were explicitly approved by the product owner on 5 December 2026. The earlier pending-approval status in this matrix is superseded.
- Identity and Workspace OpenAPI contracts now reflect the approved baseline: canonical email identity; minimal /auth/me; Personal/OWNER-only workspace responses; cursor pagination; RFC 9457 Problem Details; registration/setup idempotency; generic repeated-registration behavior; bounded refresh retry recovery; Gateway plus service-side JWT validation; /api/v1 compatibility policy.
- Exact refresh lost-response grace duration and persistence mechanics remain open for implementation threat review and failure tests. Numeric rate limits, actual deployment Origin/CORS allowlist, issuer/audience values, signing-key custody/rotation runbooks, audit retention and independent security review remain open.
- Latest contract validation on prior head 1d609511611d388dad140d80f3b203b9752e466f failed because Workspace OpenAPI referenced components/responses/InvalidRequest while defining it under components/schemas. Platform Foundation CI passed on that prior head, but contract validation did not.
- API approval does not authorize production implementation. Next gate: service-owner review and freeze of the corrected OpenAPI contracts, then logical database/data ownership and migration contracts, messaging operational decisions, and approved frontend UX/state designs. Production services remain blocked until all applicable gates pass.


## 12. Approved API contract validation — 5 December 2026

- Final Identity/Workspace OpenAPI contracts and strengthened validator are on branch head 4c88af44bd884be4c99f1648ce2c841c89c60e03.
- WP-04 Contract Validation run 47442372991 passed on that exact head. It validates event schemas/fixtures, OpenAPI 3.1 documents, all local JSON Pointer references, approved ProblemDetails structure, registration/setup idempotency declarations and the Workspace response-component structure.
- Platform Foundation CI run 47442372960 passed all four jobs on that exact head: backend, frontend, hygiene and infrastructure. The first backend attempt hit the known transient Maven Wrapper SHA-256 verification failure; retrying only the failed backend job succeeded. Infrastructure readiness/recovery, frontend checks and hygiene passed.
- API-01–API-13 are now recorded as product-owner approved. Service-owner review and the remaining database, messaging, UX, test and independent security gates remain open. No production service, executable migration or API endpoint has been implemented.


### Database decision approval — 5 December 2026

DB-01 through DB-10 in `WP-04-DATABASE-CONTRACTS.md` revision 1.1 are approved by the product owner as proposed. This freezes the logical baseline only. Service-owner review and implementation gates remain open; no executable SQL, Flyway migrations, production service modules or database roles are authorized by this approval alone.


### Pre-implementation architecture review — 5 December 2026

- Reviewed the product-owner-approved WP-04 API, security and database contracts against the provisioning lifecycle, microservice ownership boundaries, RabbitMQ topology and observability conventions.
- Confirmed the core service ownership and local transaction design. Identified P1/P2 refinements R-01–R-11 in `PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md`.
- The review is explicitly a repository-level architecture pre-review, not a substitute for accountable service-owner, security, messaging or operations sign-off.
- Next: resolve P1 findings; obtain the named owner reviews; then freeze migration details against actual service modules and Flyway baselines. No service code or SQL was created.
