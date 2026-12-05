# Identity Lifecycle — State Matrix and Database Invariants

**Status:** R-01 contract refinement drafted; pending Identity service-owner review  
**Date:** 5 December 2026  
**Parent decision:** DB-03, API-01–API-13, SEC-01–SEC-16 and WP-04 provisioning lifecycle  
**Scope:** Cross-column invariants for Identity user status, email verification, Personal workspace provisioning, setup values and external Workspace references

> This document refines the approved logical database contract. It is not executable SQL, a migration, or proof of an existing deployed schema. Existing disabled/terminal status values must be discovered from the real Identity baseline and mapped explicitly before final SQL is authored.

## 1. Design principles

1. The Identity status and provisioning columns describe one coherent lifecycle; they are not independently editable flags.
2. Email verification is not account activation. A verified user remains `PENDING_SETUP` until the Personal workspace and OWNER membership have been provisioned and acknowledged.
3. The provisioning workflow ID is created at successful email verification, before setup submission, so the continuation credential can be bound to a stable workflow.
4. Setup fields are an atomic tuple: all three absent before setup, all three present after a successful setup submission.
5. Workspace IDs are external references. Their paired presence is enforced locally, but no cross-service foreign key or lookup is introduced.
6. A valid `PersonalWorkspaceProvisioned.v1` inbox transaction is the only approved transition to `ACTIVE`.
7. Database CHECK constraints prevent invalid stored combinations; application/domain transition guards and event validation enforce who may make a valid transition.

## 2. Canonical lifecycle matrix

The following four rows are the only normal first-slice lifecycle states.

| State | `status` | `email_verified_at` | `workspace_provisioning_status` | `provisioning_id` | Setup tuple: country/currency/name | `workspace_id` + `owner_membership_id` |
|---|---|---|---|---|---|---|
| Registration pending | `PENDING_VERIFICATION` | NULL | `NOT_REQUESTED` | NULL | all NULL | both NULL |
| Verified; setup not submitted | `PENDING_SETUP` | NOT NULL | `NOT_REQUESTED` | NOT NULL | all NULL | both NULL |
| Setup submitted; provisioning pending | `PENDING_SETUP` | NOT NULL | `REQUESTED` | NOT NULL | all NOT NULL | both NULL |
| Provisioning complete | `ACTIVE` | NOT NULL | `PROVISIONED` | NOT NULL | all NOT NULL | both NOT NULL |

No other combination is valid for these three lifecycle status values.

### 2.1 Tuple-level invariants

**Setup tuple**

- Either all of `setup_country_code`, `setup_base_currency` and `setup_workspace_display_name` are NULL, or all are non-NULL.
- When present, country is uppercase ISO 3166-1 alpha-2 shape (`^[A-Z]{2}$`); currency is uppercase ISO 4217 shape (`^[A-Z]{3}$`); display name is non-empty after trimming and respects the approved 100-character limit.
- Shape constraints do not prove that a code is currently supported. The application must validate against the versioned supported-code allowlists.

**Workspace reference pair**

- `workspace_id` and `owner_membership_id` are either both NULL or both non-NULL.
- These are opaque Workspace-owned identifiers. Identity must not query Workspace DB to validate them.
- Their values may be populated only in the same Identity transaction that consumes and validates the Workspace completion event and activates the user.

**Provisioning identifier**

- `provisioning_id` is NULL only while the normal lifecycle is `PENDING_VERIFICATION`.
- It is assigned once when email verification succeeds and remains stable through setup submission, event retries and activation.
- It must be unique when present. A repeated verification/setup operation must reuse the same workflow rather than create a second provisioning ID.

## 3. Allowed transition table

| From | Trigger / guard | To | Same-transaction persistence requirements |
|---|---|---|---|
| No user | Registration accepted | `PENDING_VERIFICATION` | Insert user, password hash, display/canonical email and verification challenge; no provisioning ID, setup fields, Workspace references or provisioning event |
| `PENDING_VERIFICATION` | Valid, unexpired, unused verification challenge; lock/version-check user and challenge | `PENDING_SETUP` / `NOT_REQUESTED` | Consume challenge; set `email_verified_at`; assign stable `provisioning_id`; issue setup continuation credential bound to user + provisioning ID; do not write `UserEmailVerified.v1` |
| `PENDING_SETUP` / `NOT_REQUESTED` | Valid continuation credential; valid setup tuple; idempotency key accepted | `PENDING_SETUP` / `REQUESTED` | Persist all setup fields and exactly one `UserEmailVerified.v1` outbox record, plus safe idempotency outcome, in one Identity DB transaction |
| `PENDING_SETUP` / `REQUESTED` | Valid `PersonalWorkspaceProvisioned.v1`; authenticated producer; schema/version valid; user + provisioning ID + correlation + workspace type match | `ACTIVE` / `PROVISIONED` | Insert/claim inbox event; persist both external Workspace references; transition status; mark inbox processed; commit atomically |
| `ACTIVE` / `PROVISIONED` | Exact duplicate completion event for same event identity and same workflow/workspace references | No state change | Inbox deduplication; acknowledge only under approved consumer semantics |
| `ACTIVE` / `PROVISIONED` | Conflicting event or a different workspace/provisioning identity | No state change | Quarantine and alert; never overwrite the active Workspace references |

### 3.1 Forbidden transitions

- `PENDING_VERIFICATION` → `ACTIVE` directly.
- `PENDING_VERIFICATION` → `PENDING_SETUP/REQUESTED` without a successful verification and setup submission.
- `PENDING_SETUP/NOT_REQUESTED` → `ACTIVE`.
- `PENDING_SETUP/REQUESTED` → `ACTIVE` without a valid, authenticated `PersonalWorkspaceProvisioned.v1` completion event.
- `PENDING_SETUP/REQUESTED` → `PENDING_SETUP/NOT_REQUESTED` by clearing setup fields or deleting the outbox event after commit.
- Any transition that changes `provisioning_id` after it has been assigned.
- Any partial setup tuple or partial Workspace-reference pair.
- Any update that changes Workspace references for an already `ACTIVE` user as a side effect of duplicate delivery.

## 4. Database CHECK constraint design

The final migration must implement the following logical predicates using named PostgreSQL CHECK constraints. The snippets are design expressions, not ready-to-run migration SQL; actual table/column names and legacy statuses must be verified first.

### 4.1 Setup tuple all-or-none and shape

```sql
(
  setup_country_code IS NULL
  AND setup_base_currency IS NULL
  AND setup_workspace_display_name IS NULL
)
OR
(
  setup_country_code IS NOT NULL
  AND setup_base_currency IS NOT NULL
  AND setup_workspace_display_name IS NOT NULL
  AND setup_country_code ~ '^[A-Z]{2}$'
  AND setup_base_currency ~ '^[A-Z]{3}$'
  AND btrim(setup_workspace_display_name) <> ''
  AND char_length(setup_workspace_display_name) <= 100
)
```

### 4.2 Workspace reference pair all-or-none

```sql
(
  workspace_id IS NULL
  AND owner_membership_id IS NULL
)
OR
(
  workspace_id IS NOT NULL
  AND owner_membership_id IS NOT NULL
)
```

### 4.3 Normal lifecycle cross-column constraint

The cross-column CHECK must be equivalent to the following exhaustive alternatives for the three normal lifecycle statuses:

```sql
(
  status = 'PENDING_VERIFICATION'
  AND email_verified_at IS NULL
  AND workspace_provisioning_status = 'NOT_REQUESTED'
  AND provisioning_id IS NULL
  AND setup_country_code IS NULL
  AND setup_base_currency IS NULL
  AND setup_workspace_display_name IS NULL
  AND workspace_id IS NULL
  AND owner_membership_id IS NULL
)
OR
(
  status = 'PENDING_SETUP'
  AND email_verified_at IS NOT NULL
  AND provisioning_id IS NOT NULL
  AND workspace_id IS NULL
  AND owner_membership_id IS NULL
  AND
  (
    (
      workspace_provisioning_status = 'NOT_REQUESTED'
      AND setup_country_code IS NULL
      AND setup_base_currency IS NULL
      AND setup_workspace_display_name IS NULL
    )
    OR
    (
      workspace_provisioning_status = 'REQUESTED'
      AND setup_country_code IS NOT NULL
      AND setup_base_currency IS NOT NULL
      AND setup_workspace_display_name IS NOT NULL
    )
  )
)
OR
(
  status = 'ACTIVE'
  AND email_verified_at IS NOT NULL
  AND provisioning_id IS NOT NULL
  AND workspace_provisioning_status = 'PROVISIONED'
  AND setup_country_code IS NOT NULL
  AND setup_base_currency IS NOT NULL
  AND setup_workspace_display_name IS NOT NULL
  AND workspace_id IS NOT NULL
  AND owner_membership_id IS NOT NULL
)
```

The standalone tuple constraints in §4.1–4.2 remain useful even with the exhaustive cross-column constraint: they make each invariant independently visible and provide clearer constraint names/failure diagnostics. PostgreSQL CHECK expressions must be written with explicit NULL predicates so SQL three-valued logic cannot allow an unknown result to pass unintentionally.

### 4.4 Unique provisioning identifier

Use a partial unique index equivalent to:

```sql
CREATE UNIQUE INDEX ... ON users (provisioning_id)
WHERE provisioning_id IS NOT NULL;
```

The actual index name and migration version must follow the verified Identity service migration conventions.

### 4.5 Legacy disabled/terminal statuses — mandatory baseline gate

Do not invent status names or assume their semantics. Before finalizing the status CHECK:

1. Inspect the actual Identity domain enum, persistence mapping, API behavior, tests, current database constraints and production/development baseline data.
2. List every existing disabled, locked, suspended, deleted or other terminal status exactly as it exists; do not assume all such names exist.
3. For each discovered status, decide with the Identity owner whether it is an access-control overlay that preserves the user's last valid lifecycle checkpoint, or a distinct lifecycle state with different column invariants.
4. If it preserves the checkpoint, permit only one of the four valid lifecycle tuples in §2 while keeping the terminal status non-authenticating. If it has distinct semantics, define its own explicit cross-column branch and transition rules.
5. Add each confirmed status explicitly to the status CHECK and test its permitted combinations. Do not use a catch-all branch such as `status NOT IN (...)` that bypasses lifecycle validation.
6. If existing rows cannot be mapped unambiguously, stop the migration and require explicit remediation. Do not silently activate, demote, delete or synthesize data.

Until this inspection is complete, the status CHECK is a contract specification and not executable SQL.

## 5. Application and transaction guards

Database constraints do not establish event authenticity or transition authorization. The Identity application must additionally:

- Use conditional updates or row locking/version checks for verification, setup submission and activation.
- Validate the event's authenticated broker principal against the allowed Workspace producer; the JSON `producer` field is not itself proof of identity.
- Validate event type/version, event ID, correlation ID, provisioning ID, Identity user ID, PERSONAL workspace type and both Workspace identifiers before activation.
- Commit inbox row + user transition + external references in one Identity DB transaction; acknowledge broker delivery only after commit.
- Treat exact duplicate completion as idempotent; quarantine same event ID with different immutable content and any conflicting provisioning/workspace identity.
- Ensure login/session creation only accepts `ACTIVE` users. A database CHECK does not replace this authorization guard.

## 6. Required tests

### Positive state tests

- Registration creates the exact `PENDING_VERIFICATION` tuple.
- Verification creates the exact `PENDING_SETUP/NOT_REQUESTED` tuple with a stable provisioning ID.
- Setup submission creates the exact `PENDING_SETUP/REQUESTED` tuple with all setup values and no Workspace references.
- Valid completion creates the exact `ACTIVE/PROVISIONED` tuple with both Workspace references.
- Confirmed legacy terminal statuses preserve only the explicitly approved prior lifecycle tuple.

### Negative constraint tests

For each normal lifecycle status, attempt each invalid provisioning status, missing/unexpected verification timestamp, missing/unexpected provisioning ID, partial setup tuple and partial Workspace-reference pair. Also test:

- `PENDING_VERIFICATION` with verification timestamp or provisioning ID.
- `PENDING_SETUP/NOT_REQUESTED` with any setup value or Workspace reference.
- `PENDING_SETUP/REQUESTED` with a missing setup value or any Workspace reference.
- `PENDING_SETUP/PROVISIONED` and `ACTIVE/NOT_REQUESTED` or `ACTIVE/REQUESTED`.
- `ACTIVE` with missing verification timestamp, provisioning ID, setup value or either Workspace reference.
- Invalid country/currency shape and blank/overlength workspace display name.
- Duplicate non-NULL provisioning ID.
- Any unrecognized status value.

### Transition and migration tests

- Concurrent verification attempts consume one challenge and assign one provisioning ID.
- Concurrent identical setup requests produce one provisioning outbox event.
- Duplicate completion delivery does not change the active tuple or references.
- Wrong producer, wrong user, wrong provisioning ID, wrong correlation or conflicting Workspace IDs cannot activate the user.
- Fresh-install and supported-upgrade tests preserve valid existing users.
- A legacy status or row that cannot be mapped causes a migration preflight failure, not an implicit status conversion.

## 7. Acceptance and ownership

| Item | Owner | Status |
|---|---|---|
| Logical four-state lifecycle and invariants | Product owner / Identity owner | Product-owner lifecycle intent approved; detailed R-01 refinement pending Identity owner review |
| Legacy status inventory and mapping | Identity service owner | Pending actual service/baseline inspection |
| Named PostgreSQL constraints and index names | Identity service owner | Pending service schema/Flyway conventions |
| Positive/negative PostgreSQL integration tests | Identity service owner | Not implemented |
| Migration preflight and upgrade verification | Identity service owner + data/operations owner | Not implemented |

**Exit condition for R-01:** Identity service owner accepts the matrix, confirms legacy status mapping from the real baseline, and approves the final constraint/test plan. Only then may this contract be translated into executable Flyway SQL as part of the approved service implementation gate.

## 8. References

- `docs/architecture/WP-04-DATABASE-CONTRACTS.md` — approved logical database baseline.
- `docs/architecture/PHASE-2-IDENTITY-WORKSPACE-PRE-IMPLEMENTATION-REVIEW.md` — finding R-01.
- `docs/architecture/WP-04-IDENTITY-WORKSPACE-PROVISIONING-CONTRACT.md` — approved provisioning lifecycle.
- `contracts/openapi/identity-v1.yaml` — approved Identity API contract.
