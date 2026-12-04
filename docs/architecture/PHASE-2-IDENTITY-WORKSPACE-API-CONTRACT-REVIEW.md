# Phase 2 — Identity and Workspace API Contract Review

**Status:** Draft proposals created; product, security and service-owner review required  
**Date:** 4 December 2026  
**Governing baseline:** Architecture Blueprint v1.2, WP-04 provisioning contract, six approved WP-04 decisions, Engineering Coding Standards

## 1. Purpose

This review pack turns the approved Identity–Workspace responsibilities into versioned OpenAPI 3.1 proposals. It is not production authorization. API fields or behaviors marked unresolved must not be implemented until the corresponding decision is approved.

### Contract files

- `contracts/openapi/identity-v1.yaml` — proposed Identity registration, verification, setup, login, refresh, logout and current-user operations.
- `contracts/openapi/workspace-v1.yaml` — proposed authenticated workspace list and detail reads.
- `contracts/openapi/identity-wp04-setup.yaml` — original WP-04 setup-only proposal retained temporarily as a compatibility/reference artifact. Once Identity v1 is approved, decide whether to remove it or keep a generated compatibility subset; do not allow the two files to drift.

Both new contracts carry `x-contract-status: proposed-for-product-and-security-review`. They are not yet approved API contracts.

## 2. Service ownership and routing

| API responsibility | Owner | Rule |
|---|---|---|
| Registration, credentials, verification, login, refresh, logout and current Identity profile | Identity Service | Identity alone owns credentials, verification and account activation |
| Workspace list/detail and caller membership context | Workspace Service | Workspace alone owns workspace, membership, role and permission records |
| Initial Personal workspace creation | Workspace Service via approved event consumer | Not a client-facing create endpoint; triggered only by Identity's committed `UserEmailVerified.v1` |
| Browser-facing routing, correlation, edge rate limits and authentication propagation | API Gateway/BFF | Gateway is an edge component, not an owner of business data or identity state |

The browser calls the Gateway's versioned public API. Internal service routes and service-to-service authentication must be documented in the gateway/service deployment contract; do not expose internal service hostnames to the browser.

## 3. Identity API proposal

| Operation | Proposed endpoint | Purpose | Key invariant |
|---|---|---|---|
| Register | `POST /api/v1/auth/register` | Create pending identity and initiate verification | State is `PENDING_VERIFICATION`; no Workspace provisioning |
| Resend verification | `POST /api/v1/auth/resend-verification` | Request another verification message | Generic response; no email enumeration |
| Verify email | `POST /api/v1/auth/verify-email` | Consume one-time verification challenge | Moves to `PENDING_SETUP`; does not publish provisioning event |
| Submit setup | `POST /api/v1/auth/setup` | Persist country, currency, workspace name and provisioning intent | One local transaction writes setup data and `UserEmailVerified.v1` outbox |
| Read setup status | `GET /api/v1/auth/setup-status` | Poll provisioning completion | Scoped continuation proof only; `PENDING_SETUP` or `READY` |
| Login | `POST /api/v1/auth/login` | Authenticate eligible user | Tokens only for `ACTIVE` |
| Refresh | `POST /api/v1/auth/refresh` | Rotate refresh session and issue access token | Refresh reuse detection; cookie and CSRF rules must be approved |
| Logout | `POST /api/v1/auth/logout` | Revoke current refresh session | Clear cookie; revocation semantics approved by security |
| Current identity | `GET /api/v1/auth/me` | Read authenticated Identity profile | No Workspace or financial data |

### 3.1 Approved lifecycle invariants retained

1. Registration creates `PENDING_VERIFICATION`.
2. Verification consumes a valid single-use challenge and transitions to `PENDING_SETUP`.
3. Verification itself does not publish `UserEmailVerified.v1`.
4. Setup submission validates and persists country, base currency and workspace display name, then writes the outbox event atomically.
5. Workspace provisions one Personal workspace and OWNER membership, then emits `WorkspaceCreated.v1` and `PersonalWorkspaceProvisioned.v1` atomically with its local records.
6. Identity activates the user only after it consumes and commits a valid completion event.
7. No normal access or refresh token is issued before `ACTIVE`.

### 3.2 Registration payload proposal

The initial schema proposes `email` and `password` only. It deliberately does not invent a legal name, display name, phone number or profile field. Confirm whether the first registration screen needs any additional Identity-owned profile fields before freezing the contract.

### 3.3 Session contract proposal

- Access token is returned in the response body and held in Angular memory, never localStorage/sessionStorage.
- Refresh credential is delivered in a Secure, HttpOnly cookie and rotated by the refresh endpoint.
- Login/refresh responses are non-cacheable.
- Access and refresh token lifetimes, signing-key policy, cookie attributes and CSRF design remain security decisions.
- Identity is the authority for user status; Workspace is the authority for membership and workspace permissions.

## 4. Workspace API proposal

| Operation | Proposed endpoint | Purpose | Key invariant |
|---|---|---|---|
| List my workspaces | `GET /api/v1/workspaces` | Return workspaces for the authenticated user | Only active memberships are returned |
| Get workspace | `GET /api/v1/workspaces/{workspaceId}` | Return workspace details and caller's membership role | Server revalidates membership for every request |

The first release provisions a Personal workspace through the approved event flow. The proposal intentionally does not expose a public create-Personal-workspace endpoint, and does not yet expose Family/Business creation, invitations, membership mutation or role administration. Those require separately approved product journeys and authorization contracts.

Workspace IDs supplied by a client are selectors, never proof of access. Inaccessible and unknown workspace IDs should have a non-enumerating response policy approved by security. No cross-service database reads are permitted.

## 5. Decisions required before contract approval

### 5.1 Product and data shape

- [ ] Confirm whether registration collects only email/password or also a user display name / legal name.
- [ ] Confirm canonical email normalization, case handling and uniqueness semantics.
- [ ] Confirm whether `/auth/me` returns only userId/email/status or includes approved profile attributes.
- [ ] Confirm workspace summary/detail fields and whether status is visible to members.
- [ ] Confirm whether membership role is sufficient for the first frontend or whether a permission summary is required.
- [ ] Confirm whether Workspace list needs cursor pagination now or can begin as an unpaginated bounded list.
- [ ] Confirm whether membership listing, invitations, role changes and workspace settings are explicitly outside the first Identity/Workspace slice.

### 5.2 Security and privacy — no values are silently selected

- [ ] Password policy, maximum length, breach-password checks and password hashing algorithm/parameters.
- [ ] Email verification token TTL, entropy, resend throttling, token invalidation and delivery failure/recovery.
- [ ] Setup-continuation token exact TTL, rotation/revocation, expiry response and secure delivery mechanism.
- [ ] Access-token TTL, issuer, audience, claims, signing algorithm, key storage and rotation/compromise procedure.
- [ ] Refresh-token idle/absolute lifetime, rotation concurrency, reuse detection, family revocation and logout behavior.
- [ ] Exact refresh-cookie name, Path, Domain policy, SameSite, Secure and HttpOnly attributes.
- [ ] CSRF mechanism, token issuance, required origins and which cookie-authenticated endpoints require validation.
- [ ] Registration/login/resend/verification/setup/status rate limits and abuse controls.
- [ ] Email enumeration and response timing policy.
- [ ] CORS/browser-origin policy and Gateway-to-service identity propagation.
- [ ] Audit fields, privacy minimization, retention, deletion and redaction.

### 5.3 API behavior and compatibility

- [ ] Decide standard error format: retain the current `code/message/fieldErrors` envelope or adopt RFC 9457 Problem Details consistently.
- [ ] Freeze status codes and stable error codes for invalid input, duplicate/conflicting commands, unauthenticated, forbidden, not found, rate limited and dependency failure.
- [ ] Decide idempotency-key requirements for registration, resend, setup and session operations.
- [ ] Define repeated registration behavior for an existing pending, active or disabled email address without enabling enumeration.
- [ ] Define refresh-token concurrent request behavior and whether a retry can safely recover a lost response.
- [ ] Define API deprecation/version compatibility policy and OpenAPI generated-client workflow.
- [ ] Decide whether the legacy setup-only OpenAPI file is removed after v1 approval or retained as a checked subset.

### 5.4 Workspace authorization and operations

- [ ] Confirm access-token validation model: Gateway validation plus service-side trusted identity propagation, direct service validation, or both. Do not trust arbitrary client-supplied identity headers.
- [ ] Define role/permission response shape and how permission changes take effect for existing sessions.
- [ ] Define not-found versus forbidden behavior for workspace IDs.
- [ ] Define workspace status behavior for suspended/archived workspaces.
- [ ] Define pagination if multiple workspace membership count requires it.
- [ ] Define service-to-service authentication and internal route exposure policy.

## 6. Existing approved behavior that must not be reopened implicitly

- Event-driven Personal workspace provisioning and all six WP-04 decisions remain approved.
- The shared event envelope and payload schemas remain the source of event payload truth.
- RabbitMQ exchanges, independent consumer queues, publisher confirms, manual acknowledgement after local commit, consumer-specific retry/DLQ and the approved retry schedule remain the agreed direction.
- The exact continuation token TTL, retention, alert thresholds and quorum-queue sizing remain unresolved.
- Logical database contracts are proposals only. Do not author Flyway SQL until service modules/baselines, schema ownership and migration approach are reviewed.

## 7. Validation and approval process

1. Product owner reviews the operation inventory, registration fields and workspace response fields.
2. Security review resolves all session, credential, cookie, CSRF, abuse and privacy decisions.
3. Identity and Workspace service owners review service boundaries, status codes, error behavior and idempotency.
4. Update OpenAPI schemas/examples from the approved decisions.
5. Validate all OpenAPI 3.1 documents in CI and add request/response contract fixtures.
6. Review database contracts and migration order against real service modules before executable migrations.
7. Obtain explicit approval of both API contracts and the frontend UX/state designs before production implementation.

## 8. Current non-claims

- No Identity or Workspace production service has been created.
- No endpoint in these proposals is implemented or deployed.
- No password policy, token TTL, cookie policy, CSRF mechanism, rate-limit value, pagination policy or retention value is approved by this document.
- CI OpenAPI validation proves document structure only; it does not prove API behavior, security or production readiness.


## 9. Security recommendation pack — 4 December 2026

- Added `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-SECURITY-DECISIONS.md` as an approval-ready recommendation pack. It is explicitly proposed, not approved policy.
- Recommendations cover password length/composition/blocklist and Argon2id hashing; 24-hour email-verification and setup-continuation credentials; 10-minute access JWTs; asymmetric signing/key rotation; opaque rotating refresh tokens with 7-day idle/30-day absolute lifetime; refresh reuse detection; cookie/CSRF; abuse controls; enumeration; Gateway/service trust; audit/privacy and security tests.
- The cookie recommendation is `__Host-finsight_refresh` with Secure, HttpOnly, SameSite=Lax, Path=/ and no Domain. This intentionally supersedes the earlier narrow-path cookie candidate as a recommendation only; no OpenAPI schema has been changed pending approval.
- Password recommendations are grounded in NIST SP 800-63B-4 and OWASP guidance. See the security decision document's references.
- All SEC-01 through SEC-16 decisions remain pending explicit product-owner/security approval. Numeric rate limits, retention, setup-token transport details, refresh concurrency recovery, MFA scope and operational thresholds remain open.
- No production service, endpoint, migration, token implementation, cookie, CSRF mechanism or security policy has been implemented.
