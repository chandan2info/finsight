# Phase 2 — Identity and Workspace Security Decisions

**Status:** SEC-01–SEC-16 approved by the product owner on 4 December 2026; implementation and independent security assurance gates remain open  
**Date:** 4 December 2026  
**Scope:** First Identity/Workspace release, browser-based Angular client, API Gateway, Java/Spring Boot services  
**Governing baseline:** Architecture Blueprint v1.2, approved WP-04 lifecycle decisions, Identity/Workspace OpenAPI proposals, Engineering Coding Standards

## 1. Purpose and decision status

This document records the product owner's explicit approval of SEC-01–SEC-16 on 4 December 2026. The approved baseline is authoritative for Phase 2 contract design. This is product-owner approval, not an independent penetration test, formal security certification or deployment sign-off. Unspecified operational parameters (including exact rate-limit thresholds, audit retention periods, alert thresholds, deployment origins and refresh concurrency recovery details) must be finalized and tested before production release.

The approved WP-04 lifecycle remains unchanged:
- Registration creates `PENDING_VERIFICATION`.
- Email verification transitions to `PENDING_SETUP`; verification alone does not publish `UserEmailVerified.v1`.
- Validated post-verification setup persists country, base currency and workspace display name and writes the outbox event atomically.
- Workspace provisions the Personal workspace and OWNER membership and emits completion events transactionally.
- Identity activates the user only after consuming the valid provisioning completion event.
- No normal access or refresh token is issued before `ACTIVE`.

## 2. Decision register

| ID | Area | Recommended baseline | Status |
|---|---|---|---|
| SEC-01 | Password length | Minimum 15 characters for password-only login; maximum at least 128 characters; accept spaces and Unicode | Approved by product owner |
| SEC-02 | Password composition | No upper/lower/digit/symbol composition rules; block common, expected and known-compromised passwords; no routine forced rotation | Approved by product owner |
| SEC-03 | Password hashing | Argon2id, benchmarked on deployment hardware; start at or above OWASP minimum 19 MiB memory, 2 iterations, parallelism 1; tune upward where capacity permits | Approved by product owner |
| SEC-04 | Email verification | Single-use, cryptographically random opaque token; 24-hour expiry; hash at rest; resend invalidates prior unused tokens | Approved by product owner |
| SEC-05 | Setup continuation | Separate, narrowly scoped opaque capability; 24-hour expiry; hash at rest; setup-submission and status-only access; no workspace or account access | Approved by product owner |
| SEC-06 | Access token | Signed JWT, 10-minute expiry; audience-restricted; minimal claims; held in Angular memory only | Approved by product owner |
| SEC-07 | JWT signing | Asymmetric RS256 with `kid`, private key held in managed secret/KMS facility; public-key distribution to services; overlap during rotation | Approved by product owner |
| SEC-08 | Refresh credential | Opaque random token, not JWT; 7-day idle and 30-day absolute session lifetime; rotate on every successful use | Approved by product owner |
| SEC-09 | Refresh reuse | Token-family reuse detection; revoke the family/session on confirmed reuse; require fresh login; audit security event | Approved by product owner |
| SEC-10 | Refresh cookie | `__Host-finsight_refresh`; Secure, HttpOnly, SameSite=Lax, Path=/, no Domain; HTTPS only | Approved by product owner |
| SEC-11 | CSRF | Server-bound synchronizer token in a custom header for cookie-authenticated state-changing endpoints, plus strict Origin validation and SameSite defense-in-depth | Approved by product owner |
| SEC-12 | Rate limits | Layered per-IP/network and per-account or normalized-identifier limits; progressive delay; avoid permanent lockout as the sole control | Approved by product owner |
| SEC-13 | Enumeration | Generic externally visible responses for registration, resend and login; equivalent processing paths where practical | Approved by product owner |
| SEC-14 | MFA | Design for future MFA/passkeys; require step-up for sensitive account/security changes when introduced; privileged staff/admin access must receive a separate threat review | Approved by product owner |
| SEC-15 | Transport and browser policy | TLS everywhere, HSTS at public edge, exact allowlisted CORS origins, no wildcard credentialed CORS | Approved by product owner |
| SEC-16 | Audit/privacy | Security event audit with actor, outcome, timestamp, correlation ID and minimal context; never log passwords, tokens, cookies or secrets | Approved by product owner |

## 3. Password policy

### Recommended user-facing rules
1. Require at least 15 characters because the first release uses password-only authentication.
2. Permit at least 128 characters; never silently truncate.
3. Accept spaces and Unicode. Define and test consistent Unicode NFC normalization before hashing if Unicode passwords are supported.
4. Do not require uppercase/lowercase/digit/symbol combinations.
5. Compare the complete proposed password against a blocklist of common, expected, service-specific and known-compromised passwords.
6. Permit password managers, paste and autofill. Do not require periodic password changes; force reset only after credible compromise or user-initiated recovery.
7. Do not use security questions or password hints.

### Hashing recommendation
Use Argon2id with a unique random salt per password. OWASP currently lists 19 MiB memory, two iterations and parallelism one as a minimum configuration. Treat this as a floor, not a target ceiling: benchmark under expected concurrent login load and increase cost while protecting service availability. Store the algorithm and parameters with each hash to support gradual rehashing. A separately managed pepper is optional defense-in-depth, not a substitute for hashing or key management.

Do not use plain SHA-256/SHA-512, reversible encryption, or a home-grown password scheme. If Argon2id is unavailable in the approved runtime/library, security must approve a fallback such as scrypt or a policy-compliant PBKDF2 configuration before implementation.

## 4. Verification and setup-continuation credentials

### Email verification
- Generate an opaque token using a cryptographically secure random generator with at least 256 bits of entropy.
- Recommend 24-hour expiry, single use, and server-side hashed storage.
- Resending creates a new token and invalidates previous unused tokens for the same pending identity.
- Rate-limit resend by account/normalized email and source network; use generic responses so the endpoint does not reveal account existence.
- Verification only transitions the user to `PENDING_SETUP`. It must not publish `UserEmailVerified.v1`.

### Setup continuation
- Use a credential distinct from the email-verification token.
- Scope it only to submitting the approved post-verification setup and checking provisioning status; it must not authenticate general APIs, expose workspaces, or issue normal access tokens.
- Recommend 24-hour expiry, hashed storage, single-use for setup submission, and narrowly defined status polling after submission.
- The status credential must remain usable long enough to recover from asynchronous provisioning delay, but it must expire and be revocable. Return only a minimal state such as `PENDING_SETUP` or `READY`.
- Do not put credentials in URLs, analytics, browser storage or logs. Prefer a protected response body followed by in-memory handling, or a carefully scoped HttpOnly cookie if the final browser topology requires it.

The exact continuation-token transport, whether setup submission consumes one token while a separate status token remains valid, and recovery after expiry require contract-level agreement.

## 5. Access and refresh sessions

### Access token
- Recommend a 10-minute JWT lifetime.
- Include only stable, necessary claims: issuer, subject, audience, issued-at, expiry, token ID and narrowly defined authentication/session context.
- Do not embed mutable workspace permissions as long-lived truth. Workspace must revalidate current membership and authorization for each protected operation.
- Avoid sensitive personal or financial data in JWT claims.
- Angular keeps the access token in memory only. Do not persist it in localStorage, sessionStorage, IndexedDB or logs.

### Signing and validation
- Recommend RS256 for broad library and service interoperability; use a unique key pair dedicated to access-token signing.
- Include `kid`; publish/serve public keys through a controlled JWKS endpoint or equivalent trusted configuration.
- Keep private keys outside source control and application images, using a managed secret/KMS facility with least-privilege access and audit.
- Rotate keys with an overlap window: publish the new public key before signing with it, then stop signing with the old key and retain its public key until all old tokens expire plus clock-skew allowance.
- Pin accepted algorithms in configuration; never trust the token's algorithm choice. Validate signature, issuer, audience, expiry and not-before consistently.
- Define an emergency key-compromise procedure that can invalidate affected sessions/tokens.

### Refresh credential and rotation
- Prefer a high-entropy opaque refresh token backed by a server-side session record, rather than a refresh JWT.
- Recommend 7-day inactivity expiry and 30-day absolute expiry, both enforced server-side.
- Rotate on every successful refresh. Persist only a cryptographic hash of the token.
- Track token family, generation, issue/last-use times, expiry, revocation and relevant security metadata.
- Detect reuse of an already-rotated token and revoke the family. Define a narrow concurrency/retry strategy so legitimate parallel refresh requests or a lost response do not cause unpredictable user lockout.
- Logout revokes the current refresh session/family and expires the cookie. Logout-all and password-reset revocation semantics should be specified before those capabilities are exposed.
- Reauthentication should be required after password/email changes and other high-risk account events.

## 6. Refresh cookie and CSRF

### Cookie recommendation
Use:

`Set-Cookie: __Host-finsight_refresh=<opaque-value>; Path=/; Secure; HttpOnly; SameSite=Lax`

Do not set a `Domain` attribute. The `__Host-` prefix requires Secure, no Domain and Path=/; this is intentionally broader in path than the earlier draft's narrow-path idea, but provides stronger host binding. Keep the cookie host dedicated to the trusted application/API origin where possible. Never use this cookie over plain HTTP, including production-like environments.

If deployment topology makes the `__Host-` requirements impossible, security must approve an alternative such as `__Secure-` with explicit cookie scope and subdomain threat analysis. Do not silently weaken cookie attributes.

### CSRF recommendation
Because browsers automatically attach refresh cookies, protect refresh and logout (and any future cookie-authenticated mutation) with:
1. A server-generated synchronizer token bound to the refresh session, returned through a same-origin CSRF bootstrap endpoint and held in Angular memory.
2. A custom request header such as `X-CSRF-Token` on protected requests.
3. Strict allowlisting and exact comparison of the `Origin` header; use a carefully validated Referer fallback only where Origin is absent. Reject `Origin: null` and unexpected origins.
4. SameSite=Lax as defense-in-depth, not the only CSRF control.
5. No state-changing GET endpoints.

The CSRF token must not be the refresh token and must not be logged. Define how token rotation and refresh concurrency update the CSRF binding. Credentialed CORS must list exact origins; never combine credentials with wildcard origins.

## 7. Abuse prevention, enumeration and account recovery

- Apply independent limits at the Gateway and Identity service. Consider source IP/network, normalized account identifier, device/session signals and global capacity.
- Use progressive delay and risk-based challenge/step-up rather than a permanent lockout that attackers can weaponize to deny service.
- Return generic messages for registration, resend and login. Avoid materially different response timing where practical.
- Define per-operation limits for register, login, resend, verify, setup and setup-status polling. Numeric thresholds should be load-tested and threat-reviewed; do not invent a universal fixed threshold in the API schema.
- Password reset/account recovery is not currently part of the proposed endpoint inventory. Do not improvise it; add a separately reviewed recovery journey, token lifecycle and session-revocation contract before exposing it.
- Consider MFA/passkeys as a follow-on security capability; passwords and email verification alone are not phishing-resistant.

## 8. Transport, Gateway and service trust

- Enforce TLS for all public and service-to-service traffic; enable HSTS at the public edge after HTTPS deployment is confirmed.
- CORS allow only the exact production and approved development origins. Credentialed CORS must never use `*`.
- Gateway must strip client-supplied identity headers before injecting trusted identity context. Services must accept that context only over authenticated service-to-service channels or validate the access token themselves.
- Document service authentication, audience separation, internal route exposure and key rotation. Do not trust arbitrary `X-User-Id`, role or workspace headers from the browser.
- Workspace authorization remains authoritative in Workspace Service. A valid Identity token is not proof of workspace membership.
- Keep login/refresh responses non-cacheable and avoid leaking credentials through redirects, query strings, browser telemetry or error reporting.

## 9. Audit, privacy and operational controls

- Audit registration, verification, setup submission, activation, login success/failure, refresh rotation/reuse, logout, credential changes, key rotation and security-policy denials.
- Record event time, actor/account reference, outcome, correlation ID and minimal risk context. Avoid full IP retention unless justified by an approved retention/privacy policy.
- Never log plaintext passwords, password hashes, verification/setup tokens, refresh tokens, cookies, authorization headers, CSRF tokens or private keys.
- Define retention, deletion, access control, audit integrity, incident response and breach notification requirements with privacy/security review.
- Add alerts for refresh-token reuse, abnormal login failures, verification/resend abuse, unexpected key IDs, repeated CSRF failures and provisioning security anomalies.
- Thresholds, retention periods, alert destinations and incident SLAs remain unapproved until operational ownership and deployment topology are known.

## 10. Required threat and test scenarios

Before implementation approval, the security review and test plan must cover at least:
- Registration/login/resend enumeration and timing differences.
- Password blocklist, long inputs, Unicode normalization and no truncation.
- Expired, replayed, invalidated and concurrently consumed verification/setup tokens.
- No token issuance for `PENDING_VERIFICATION`, `PENDING_SETUP`, suspended or otherwise inactive users.
- Wrong issuer/audience/signature, expired token, unknown `kid`, algorithm confusion and key rotation overlap.
- Refresh rotation, lost response, parallel refresh, replay of an old token, family revocation and logout.
- Cookie flags, cookie scope, CSRF missing/invalid token, Origin mismatch, `Origin: null`, credentialed CORS and state-changing GET rejection.
- Gateway header spoofing, direct internal-service access and cross-workspace authorization attempts.
- Rate-limit behavior across distributed instances and recovery from dependency outages.
- Sensitive-data redaction in application logs, traces, metrics and error reporting.
- Provisioning event replay/out-of-order delivery and Identity activation only after valid Workspace completion.

## 11. Approval checklist

The product owner explicitly approved all SEC-01–SEC-16 on 4 December 2026. The approval applies to the recommended baseline as written. It does not waive implementation verification, independent security review, operational configuration, threat testing or release acceptance.

- [x] SEC-01–03 Password length, blocklist and Argon2id parameters.
- [x] SEC-04–05 Verification and setup-continuation credential TTL, scope, transport and invalidation.
- [x] SEC-06–07 Access JWT lifetime, claims, algorithm and key lifecycle.
- [x] SEC-08–09 Refresh lifetime, rotation, concurrency and reuse response.
- [x] SEC-10–11 Cookie attributes and CSRF design.
- [x] SEC-12–13 Abuse limits and enumeration behavior.
- [x] SEC-14 MFA/step-up scope for the first release.
- [x] SEC-15 TLS, CORS and Gateway/service trust.
- [x] SEC-16 Audit, privacy, retention and incident controls.

After approval, the OpenAPI contracts and gate matrix are updated to reflect the approved baseline. Add security-specific contract examples/tests and complete independent security and operational reviews before evaluating production implementation readiness.

## 12. References

- NIST SP 800-63B-4, Password Authenticators and Password Verifiers: https://pages.nist.gov/800-63-4/sp800-63b.html
- OWASP Password Storage Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- OWASP Session Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- OWASP CSRF Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
- OWASP JSON Web Token Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_Cheat_Sheet.html
- OWASP Authentication Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html

## 13. Non-claims

This document records product-owner-approved security policy recommendations, not a security certification, independent threat-model sign-off or production-readiness approval. No production Identity/Workspace service, token/session implementation, password hashing configuration, cookie, CSRF mechanism, rate limit, key-management integration or migration is implemented by this document.
