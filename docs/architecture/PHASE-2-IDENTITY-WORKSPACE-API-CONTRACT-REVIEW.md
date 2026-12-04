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

The product owner approved SEC-01–SEC-16 on 4 December 2026. The Identity and Workspace API contracts remain proposed for product/API and service-owner review; approval of the security baseline does not approve every API field or behavior.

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


## 5. API decision recommendations for product-owner approval

The following are proposed defaults to close the remaining API/product decisions. They are recommendations, not approvals. The OpenAPI documents remain proposals until the product owner and service owners approve these decisions.

### API-01 — Registration fields
**Recommendation:** Keep registration to `email` and `password` only. Do not collect legal name, phone number or display name in the first Identity slice. Collect only the workspace display name in the post-verification setup form, using the approved editable default `Personal`.

**Reason:** Avoid collecting profile data without a concrete first-release use case and keep the approved lifecycle simple.

### API-02 — Email canonicalization and uniqueness
**Recommendation:** Trim surrounding whitespace, normalize Unicode to NFC, normalize the domain using IDNA and lowercase the address for account identity comparison. Do not apply provider-specific transformations such as Gmail dot removal or plus-address stripping. Store the submitted/display form separately from the canonical uniqueness key. Treat the address as case-insensitive for FinSight account identity.

**Reason:** Predictable duplicate detection without provider-specific assumptions. Email delivery still uses a validated address.

### API-03 — Current Identity response
**Recommendation:** Keep `GET /auth/me` limited to `userId`, `email`, `status` and `emailVerifiedAt`. Do not include workspace membership, preferences, financial data or a profile display name in the Identity response.

### API-04 — Workspace response fields and status
**Recommendation:** Workspace summary returns `workspaceId`, `displayName`, `workspaceType=PERSONAL`, `baseCurrency`, `countryCode` and `membershipRole=OWNER`. Workspace detail adds `status` and `createdAt`. Use `ACTIVE`, `SUSPENDED`, `ARCHIVED` for workspace status. An active member may read minimal metadata/status for a suspended or archived workspace, but all financial-resource operations remain blocked by server-side authorization. No cross-service database access.

### API-05 — Membership role and permission payload
**Recommendation:** Return `membershipRole=OWNER` only in the first Personal-workspace slice. Do not return a client-authoritative permission list. Workspace Service enforces every authorization decision server-side. Additional roles/permission summaries belong to a separately approved Family/Business membership feature.

### API-06 — Workspace pagination
**Recommendation:** Cursor pagination from the first version: `limit` defaults to 20 and is bounded 1–100; `cursor` is opaque; response contains `items` and optional `nextCursor`; do not return a total count. This avoids a breaking response redesign when multiple workspaces become available.

### API-07 — First-slice membership scope
**Recommendation:** Explicitly exclude membership listing, invitations, role changes, member removal, workspace settings and Family/Business workspace creation from this first Identity/Workspace slice. Initial Personal workspace provisioning remains event-driven and creates the OWNER membership.

### API-08 — Error format and status semantics
**Recommendation:** Adopt RFC 9457 Problem Details using `application/problem+json`, with stable extension fields `code`, optional `fieldErrors` and `traceId`. Use 400 for malformed syntax, 401 for missing/invalid authentication or continuation credentials, 403 for authenticated but disallowed operations/CSRF failure, 404 for unknown or inaccessible workspace IDs, 409 for idempotency-key payload conflicts or conflicting setup submissions, 422 for syntactically valid but semantically invalid fields, and 429 with `Retry-After`. Error details must not expose whether an email is registered or whether a workspace exists.

### API-09 — Idempotency
**Recommendation:** Require `Idempotency-Key` for `POST /auth/register` and `POST /auth/setup`. Keys are opaque high-entropy client-generated values; persist a request fingerprint and outcome for 24 hours. Same key + same request replays the original response; same key + different request returns 409. Setup also retains the approved business-level identical-retry behavior. Do not require idempotency keys for login, refresh, logout or resend-verification: session rotation and resend throttling have their own semantics.

### API-10 — Repeated registration behavior
**Recommendation:** Always return the same generic 202 response for syntactically valid registration requests. If the canonical email is new, create one PENDING_VERIFICATION identity and send verification. If it already belongs to a PENDING_VERIFICATION identity, do not create a duplicate or send another message; the user uses the resend endpoint. If it belongs to an ACTIVE or otherwise ineligible identity, do not mutate account state or send mail. Keep response body and observable processing behavior as uniform as practical.

### API-11 — Refresh concurrency and recovery
**Recommendation:** Do not allow two concurrent refreshes to create two descendants from one token. Use an atomic compare-and-rotate operation. Support a narrowly bounded, short retry grace for the same token family and same client-held idempotency nonce so a lost response can recover the already-created replacement; a different reuse attempt revokes the family and requires login. Exact grace duration and storage mechanics must be specified in the implementation threat review and failure tests before implementation.

### API-12 — Service trust boundary
**Recommendation:** API Gateway validates the access JWT and applies edge policy; each downstream service also validates the JWT signature/issuer/audience/time claims using trusted public keys and independently enforces its own authorization. Never trust client-supplied identity headers. Internal service calls use authenticated workload identity; public routing to internal-only endpoints is denied.

### API-13 — Versioning and legacy contract
**Recommendation:** Keep the `/api/v1` URL versioning policy. Treat additive optional response fields as backward-compatible; do not repurpose or remove existing fields; breaking changes require a new major API version. Retain `identity-wp04-setup.yaml` as a checked lifecycle reference until the v1 Identity contract is approved and the validator explicitly verifies equivalent lifecycle invariants; then remove it in a separate reviewed change.

### Approval required

Please approve or amend API-01 through API-13. In particular, API-02 (case-insensitive canonical email identity), API-08 (RFC 9457 error format), API-09 (idempotency scope), API-11 (refresh retry grace) and API-12 (Gateway plus service-side JWT validation) affect implementation and operational behavior.

## 6. Decisions still required before contract approval

### 6.1 Product and data shape

- [ ] Confirm whether registration collects only email/password or also a user display name / legal name.
- [ ] Confirm canonical email normalization, case handling and uniqueness semantics.
- [ ] Confirm whether `/auth/me` returns only userId/email/status or includes approved profile attributes.
- [ ] Confirm workspace summary/detail fields and whether status is visible to members.
- [ ] Confirm whether membership role is sufficient for the first frontend or whether a permission summary is required.
- [ ] Confirm whether Workspace list needs cursor pagination now or can begin as an unpaginated bounded list.
- [ ] Confirm whether membership listing, invitations, role changes and workspace settings are explicitly outside the first Identity/Workspace slice.

### 6.2 Security and privacy — product-owner security baseline approved

The product owner explicitly approved SEC-01–SEC-16 in `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-SECURITY-DECISIONS.md` on 4 December 2026. The Identity OpenAPI proposal has been aligned to the approved baseline; remaining work is implementation, operational configuration and test evidence. The following implementation/operational details remain to be finalized and tested; they are not reasons to silently alter the approved policy:

- [ ] Implement and benchmark the approved password policy and Argon2id parameters; confirm the concrete upper input bound (must support at least 128 characters) and Unicode normalization behavior.
- [ ] Implement the approved 24-hour, single-use, 256-bit-entropy email verification token; set operational resend thresholds and delivery failure/recovery runbooks.
- [ ] Implement the approved 24-hour scoped setup-continuation credential and finalize secure delivery/recovery details, including whether setup submission and status polling share the same credential.
- [ ] Implement the approved 10-minute RS256 access JWT and finalize issuer/audience values, claims, key custody, rotation automation and emergency-compromise runbook.
- [ ] Implement the approved opaque refresh token, 7-day idle/30-day absolute lifetime, rotation and family reuse revocation; define and test lost-response/parallel-refresh recovery.
- [ ] Implement `__Host-finsight_refresh` with Secure, HttpOnly, SameSite=Lax, Path=/ and no Domain; verify deployment host topology supports `__Host-`.
- [ ] Implement session-bound synchronizer CSRF token, `X-CSRF-Token` on refresh/logout, same-origin bootstrap and exact Origin allowlist; finalize actual allowed origins.
- [ ] Configure and load-test layered Gateway/Identity rate limits and progressive delays; numeric thresholds remain an operational decision.
- [ ] Verify the approved generic registration/resend/login responses and timing behavior with automated tests.
- [ ] Finalize exact CORS/browser-origin allowlist and Gateway-to-service identity propagation.
- [ ] Implement approved minimal security audit fields and secret redaction; finalize retention/deletion periods, IP/device signal retention and alert thresholds.

### 6.3 API behavior and compatibility

- [ ] Select and approve the API error envelope (current proposal is `code/message/fieldErrors` versus RFC 9457 Problem Details).
- [ ] Freeze status codes and stable error codes for invalid input, duplicate/conflicting commands, unauthenticated, forbidden, not found, rate limited and dependency failure.
- [ ] Decide idempotency-key requirements for registration, resend, setup and session operations.
- [ ] Define repeated registration behavior for an existing pending, active or disabled email address without enabling enumeration.
- [ ] Define refresh-token concurrent request behavior and whether a retry can safely recover a lost response.
- [ ] Define API deprecation/version compatibility policy and OpenAPI generated-client workflow.
- [ ] Decide whether the legacy setup-only OpenAPI file is removed after v1 approval or retained as a checked subset.

### 6.4 Workspace authorization and operations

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


## 25. Product-owner approval of API-01–API-13 — 5 December 2026

The product owner explicitly approved API-01 through API-13 on 5 December 2026. This approval supersedes the earlier pending-approval language and checklist in Sections 5–8 below. It is an API product decision, not a service-owner sign-off, independent security certification or authorization to start production implementation.

Approved baseline:
- **API-01:** Registration collects email and password only; workspace display name is collected during post-verification setup.
- **API-02:** Trim whitespace, normalize Unicode to NFC, IDNA-normalize the domain and lowercase the full address for account identity/uniqueness. Preserve submitted/display form separately. Do not apply provider-specific dot/plus transformations.
- **API-03:** /auth/me returns only userId, email, status and emailVerifiedAt.
- **API-04:** Workspace summary/detail fields and statuses are frozen as proposed: workspaceId, displayName, PERSONAL type, baseCurrency, countryCode, OWNER role; detail adds status and createdAt. Active members can read minimal metadata for suspended/archived workspaces; financial operations remain blocked.
- **API-05:** OWNER is the only role in the first Personal slice. Authorization is server-side; no client-authoritative permission list.
- **API-06:** Cursor pagination, default limit 20, maximum 100, opaque cursor, items and optional nextCursor; no total count.
- **API-07:** Membership listing/mutation, invitations, role changes, member removal, workspace settings and Family/Business creation are out of scope for this first slice.
- **API-08:** RFC 9457 Problem Details using application/problem+json, with stable code, optional fieldErrors and traceId. Status policy: 400 malformed syntax, 401 unauthenticated/invalid continuation, 403 authenticated-but-disallowed/CSRF, 404 unknown or inaccessible workspace, 409 idempotency/setup conflict, 422 syntactically valid but invalid field values, and 429 with Retry-After. Avoid account/workspace enumeration.
- **API-09:** Require Idempotency-Key for registration and setup. Store request fingerprint and outcome for 24 hours; same key/same request replays the outcome; same key/different request returns 409. Setup also has business-level identical-retry idempotency.
- **API-10:** Repeated registration follows generic 202 behavior: new address creates PENDING_VERIFICATION and sends mail; existing pending address is not duplicated and receives no duplicate mail (use resend); ACTIVE/ineligible address is unchanged and receives no mail. Keep body and timing as uniform as practical.
- **API-11:** Refresh is atomic compare-and-rotate. A narrowly bounded retry for the same token family and same client nonce recovers the already-created replacement after a lost response; different reuse revokes the family. Exact grace duration and storage mechanics remain a threat-review and failure-test decision; no value is invented here.
- **API-12:** Gateway and each downstream service validate JWT signature, issuer, audience and time claims using trusted public keys. Services independently authorize. Never trust client-supplied identity headers; internal calls use authenticated workload identity; internal-only endpoints are not publicly routed.
- **API-13:** Keep /api/v1; additive optional fields are backward-compatible; do not repurpose/remove fields; breaking changes require a new major version. Retain identity-wp04-setup.yaml as a checked lifecycle reference until v1 equivalence is validated, then remove only in a separate reviewed change.

The Identity and Workspace OpenAPI documents now reflect this baseline; automated contract validation is required on the updated branch. Service-owner review, DB/migration contracts, messaging operations, UX/state designs, executable acceptance tests and independent security assurance remain open. No production code or migration is authorized by this approval alone.
