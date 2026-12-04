# FinSight Engineering Coding Standards

**Status:** Approved project-wide engineering standard — product owner approval recorded 4 December 2026  
**Applies to:** Java/Spring Boot backend microservices and Angular frontend  
**Baseline:** Architecture Blueprint v1.2 and the approved technology compatibility matrix  
**Last updated:** 4 December 2026

This document defines how FinSight code is structured, named, documented, tested and reviewed. It supplements, and does not replace, the architecture blueprint, service contracts, ADRs or the approved [Backend Module and Java Naming Conventions](../architecture/BACKEND-MODULE-AND-JAVA-NAMING-CONVENTIONS.md).

## 1. Non-negotiable engineering principles

All production code must follow these principles:

1. **Extensibility (Open/Closed):** Extend behavior through clear contracts and composition. Do not modify stable behavior unnecessarily to add a new capability. Avoid speculative extension frameworks.
2. **Readability:** Use precise names, small single-purpose functions, consistent formatting and explicit control flow. Code should communicate intent without requiring comments to decode it.
3. **Modularity and low coupling:** Keep cohesive responsibilities together. Expose narrow interfaces at real boundaries. Keep domain rules inside the owning domain/service.
4. **Maintainability and testability:** Use constructor injection and explicit dependencies. Keep side effects at system boundaries. Reuse proven logic rather than duplicating it.
5. **Simplicity:** Apply KISS and YAGNI. Do not introduce abstractions for hypothetical future needs. Prefer the Rule of Three as a review heuristic: consider extraction when the same meaningful behavior appears in three places, unless a real security, consistency or architectural boundary requires earlier extraction.
6. **Resilience and predictability:** Validate untrusted input at boundaries, fail fast with actionable errors, make retries safe, and minimize shared mutable state.
7. **Security and privacy by default:** Never log credentials, tokens, secrets, or sensitive financial data. Enforce authorization on the server and validate workspace/resource ownership on every protected operation.
8. **Evidence over claims:** Tests, builds, migrations and runtime checks must be reported only when actually executed and observed.

### 1.1 Decision hierarchy

When guidance conflicts, apply this order:

1. Product Architecture Blueprint and approved ADRs.
2. Approved service API, event, database and UX contracts.
3. This engineering standard.
4. Local implementation choices documented in code/repository documentation.

Do not use a coding-style preference to change service ownership, financial semantics, security policy, API behavior or event lifecycle.

## 2. Repository-level architecture

FinSight remains a domain-oriented microservices monorepo. Each business service owns its domain logic, persistence, migrations, API and event lifecycle, and must be independently buildable, testable, packageable and deployable.

Approved backend top-level layout:

```text
backend/
├── pom.xml
├── services/
│   ├── identity-service/
│   ├── workspace-service/
│   ├── financial-account-service/
│   ├── transaction-service/
│   ├── investment-service/
│   ├── analytics-service/
│   └── notification-service/
└── libraries/
    ├── security-starter/
    ├── observability/
    ├── messaging-starter/
    └── test-support/
```

This is a target layout, not a request to create empty modules. Add each service only when its contract and implementation gate are approved. Shared libraries contain cross-cutting technical capabilities only—not shared business rules, domain entities, repositories or service-owned persistence.

Do not create a generic monolithic runtime, umbrella business service, or catch-all `common`, `utils` or `helpers` module.

## 3. Backend Java standards

### 3.1 Service-internal structure

Use the approved service-specific package root and hexagonal dependency direction. Example for Identity:

```text
com.finsight.identity
├── api/
│   └── rest/
│       ├── controller/
│       ├── request/
│       ├── response/
│       └── mapper/
├── application/
│   ├── command/
│   ├── query/
│   ├── usecase/
│   └── port/
│       ├── in/
│       └── out/
├── domain/
│   ├── model/
│   ├── event/
│   ├── exception/
│   ├── repository/
│   └── service/
├── infrastructure/
│   ├── persistence/
│   │   ├── entity/
│   │   ├── repository/
│   │   └── mapper/
│   ├── messaging/
│   │   ├── publisher/
│   │   └── consumer/
│   ├── security/
│   └── configuration/
└── IdentityServiceApplication.java
```

Create packages only when real code needs them. A small service may initially have fewer packages. Do not create empty folders to make the tree look complete.

**Dependency direction:**

- `domain` must not depend on Spring, JPA, RabbitMQ, HTTP, or vendor frameworks.
- `application` coordinates use cases and depends on domain types and ports.
- `api` translates HTTP input/output and delegates to application use cases.
- `infrastructure` implements outbound ports and adapts external technologies.
- Domain and application code must not import infrastructure adapters.
- Dependencies point inward; use dependency inversion at actual boundaries.

### 3.2 Responsibility boundaries

| Layer | Owns | Must not own |
|---|---|---|
| API controller | HTTP mapping, request binding, boundary validation, response/status mapping | Business rules, SQL, broker publishing |
| Request/response DTO | External API shape and validation constraints | JPA annotations or domain invariants |
| Application use case | Orchestration, transaction boundary coordination, authorization context and port calls | HTTP details, vendor-specific persistence |
| Domain model/service | Business invariants, state transitions and domain behavior | Spring annotations, transport and database concerns |
| Domain repository port | Domain-oriented persistence contract | JPA/Spring Data types |
| Infrastructure adapter | SQL/JPA, broker, email, external API and framework integration | Business policy |
| Configuration | Explicit framework wiring and operational configuration | Hidden business behavior |

Controllers should remain thin. A controller should not call a Spring Data repository directly, publish a RabbitMQ message directly, or implement a multi-step business workflow.

### 3.3 Naming and Java language rules

- Use the existing [backend naming convention](../architecture/BACKEND-MODULE-AND-JAVA-NAMING-CONVENTIONS.md) as the source for package roots and type names.
- Types use PascalCase; methods and fields use lowerCamelCase; constants use UPPER_SNAKE_CASE.
- Name methods with verbs and domain terms: `verifyEmail`, `provisionPersonalWorkspace`, `findActiveMembership`.
- Name types by responsibility: `RegisterUserUseCase`, `UserRepository`, `JpaUserRepositoryAdapter`.
- Use interfaces for meaningful ports/contracts, not mechanically for every class. Do not create `XService` + `XServiceImpl` pairs unless a real boundary or multiple implementation requirement exists.
- Avoid vague names such as `Manager`, `Helper`, `Processor`, `CommonService`, `DataUtil`, `Impl` without a meaningful role, and unexplained abbreviations.
- Prefer immutable value objects and records where appropriate. Do not use records for mutable JPA entities.
- Use `BigDecimal` for monetary values. Never use `float` or `double` for money.
- Use `Instant` for event/audit timestamps and explicit date/time types for business dates. Persist and exchange timestamps in UTC.
- Use enums or validated value objects for finite domain states; do not scatter status strings.
- Avoid mutable static state. Keep configuration externalized and validated at startup.
- Use constructor injection. Avoid field injection and service-locator patterns.
- Do not catch and suppress exceptions. Translate exceptions at the appropriate boundary and preserve causes.
- Do not use broad `catch (Exception)` as normal control flow.

### 3.4 Validation and error handling

- Validate external input at the API boundary using Jakarta Bean Validation where applicable.
- Enforce domain invariants inside domain/application operations as well; HTTP validation is not a substitute for business validation.
- Fail fast before performing side effects.
- Return a stable, documented error envelope using the approved API contract (prefer RFC 9457 Problem Details where consistent with the contract).
- Do not expose stack traces, SQL details, internal hostnames, token state or sensitive identifiers in client errors.
- Distinguish validation, authentication, authorization, conflict, not-found, rate-limit and transient dependency failures.
- Make error codes stable enough for clients and support diagnostics; do not make clients parse message text.

### 3.5 Transactions, persistence and messaging

- Each service writes only to its own database and schema.
- Never use cross-service SQL, foreign keys, shared ORM entities or database joins.
- Keep transaction boundaries in application use cases or a clearly defined application transaction coordinator.
- Persist an outbox event in the same local transaction as the business state change that requires publication.
- Consumers use inbox/event identity deduplication and commit local state before acknowledging broker delivery.
- Design every retriable command and consumer for idempotency. A network timeout does not prove that an operation failed.
- Never publish domain events as a substitute for a committed state transition.
- Keep Flyway migrations service-owned, ordered, reviewed and tested from an empty database and supported upgrade baseline.
- Do not edit an already released migration; use a forward migration.
- Do not add SQL migrations until the service database contract and migration ownership are approved.

### 3.6 Dependency injection and configuration

- Use constructor injection and explicit Spring configuration.
- Keep secrets outside source control. Use environment/secret-provider configuration for credentials and signing keys.
- Validate required configuration at startup; fail fast when essential configuration is absent or malformed.
- Do not hardcode URLs, credentials, retry intervals, token TTLs or environment-specific values.
- Use typed configuration properties for grouped application settings and validate them.
- Avoid global mutable registries and hidden bean lookups.
- Add a new shared library only when multiple services need the same stable technical capability and ownership is clear.

### 3.7 Java documentation (Javadoc)

Write Javadoc for public service APIs, exported interfaces, ports, non-obvious domain invariants, extension points and types whose correct use is not self-evident.

Javadoc must explain **why, contract, constraints and side effects**, not restate the method name.

```java
/**
 * Starts the post-verification setup workflow for an identity.
 *
 * <p>The operation is idempotent for an identical setup submission. A conflicting
 * submission for the same provisioning workflow is rejected.</p>
 *
 * @param command validated country, base currency and workspace display name
 * @return the current setup workflow state
 * @throws SetupConflictException when the workflow was submitted with different values
 */
SetupStatus submitSetup(SubmitSetupCommand command);
```

Rules:

- Start with a concise summary sentence.
- Document meaningful parameters, return values, thrown domain exceptions, security constraints and idempotency semantics.
- Document units, currency, timezone, rounding and precision where relevant.
- Document thread-safety or lifecycle constraints when callers need to know them.
- Keep examples executable or clearly illustrative; never include real secrets or personal data.
- Do not add noisy Javadoc to obvious private getters/setters or trivial methods.
- Use inline comments for reasoning, invariants and non-obvious trade-offs—not narration of each line.
- Keep README, OpenAPI, event schemas and ADRs as the authoritative documentation for service usage and cross-service contracts; Javadoc is not a replacement.

### 3.8 Testing standards

Use the test pyramid and choose the narrowest test that proves the behavior:

- **Unit tests:** domain rules, value objects and use-case behavior; fast and isolated.
- **Persistence integration tests:** real PostgreSQL-compatible behavior, constraints and Flyway migrations.
- **Messaging integration tests:** RabbitMQ routing, confirms, retries, DLQ, duplicate delivery and crash windows.
- **Contract tests:** OpenAPI request/response/error compatibility and event schema compatibility.
- **Security tests:** authentication, authorization, workspace isolation, token replay/expiry, CSRF and abuse controls.
- **End-to-end tests:** critical user journeys across browser, gateway, services and infrastructure.

Test names should describe behavior, for example `submitSetup_rejectsConflictingRetry`. Avoid tests that only assert implementation details or mock every collaborator. Use deterministic fixtures, fixed clocks where time matters, and isolated data per test. No test may depend on execution order or production credentials.

## 4. Frontend Angular standards

### 4.1 Feature-based structure

Organize by business capability, not by global technical file type. Example target layout:

```text
src/app/
├── app.config.ts
├── app.routes.ts
├── core/
│   ├── auth/
│   ├── http/
│   ├── error-handling/
│   └── configuration/
├── shared/
│   ├── ui/
│   ├── forms/
│   ├── pipes/
│   └── utilities/
└── features/
    ├── identity/
    │   ├── pages/
    │   ├── components/
    │   ├── data-access/
    │   ├── state/
    │   ├── models/
    │   └── identity.routes.ts
    └── workspace/
        ├── pages/
        ├── components/
        ├── data-access/
        ├── state/
        ├── models/
        └── workspace.routes.ts
```

This is a target structure, not a requirement to create empty directories. Introduce a folder when it has real code. Keep feature-specific UI, state and API models inside that feature. `shared/` is for genuinely reusable, stateless UI or utilities; `core/` is for application-wide infrastructure. Do not use either as a dumping ground.

### 4.2 Smart and presentational components

- **Smart/page components** are route-level containers. They coordinate feature state, call a feature facade/use-case service, handle navigation and compose presentational components.
- **Presentational components** render supplied data and emit user intent. Prefer signal-based `input()` and `output()`; avoid injecting API clients or owning business workflows.
- Keep components focused and small. Extract a child component when it has a clear reusable or independently testable responsibility—not merely to reduce line count.
- Components must not contain HTTP calls, persistence logic or business calculations.
- Keep templates declarative. Do not call methods with non-trivial work from HTML templates; expose computed values and event handlers instead.

### 4.3 Services and data access

- Use injectable services for API communication, feature orchestration and state ownership.
- Separate HTTP transport clients from business-facing feature facades when this improves clarity.
- A data-access service maps API contracts to typed frontend models and handles transport concerns; it must not silently invent or substitute business data.
- A feature facade may coordinate API calls and feature state; do not create one for every feature by default.
- Do not put all application business logic into one giant service. Keep responsibilities cohesive and use domain/backend APIs as the source of business truth.
- Use Angular dependency injection; avoid module-level mutable singletons and direct global access.

### 4.4 Signals and RxJS

- Use Angular Signals (`signal`, `computed`, `effect` only when a real side effect is required) for synchronous local and view state.
- Use RxJS for asynchronous streams, HTTP composition, cancellation, retries and event streams.
- Bridge streams to templates with `toSignal()` or `async` pipe where appropriate.
- If a manual subscription is unavoidable, use `takeUntilDestroyed()` or an equivalent explicit lifecycle strategy.
- Do not subscribe manually in a component just to copy an observable value into a second mutable field.
- Avoid effects for state derivation; use `computed()` for derived state.
- Make loading, empty, success, validation, forbidden, offline, timeout and error states explicit.

### 4.5 TypeScript and template rules

- Keep TypeScript strict mode enabled. Do not weaken compiler strictness to make a build pass.
- Do not use `any`. Use precise types; use `unknown` at untrusted boundaries and narrow it before use.
- Type API request/response models from approved OpenAPI contracts. Do not duplicate loosely related inline object types across components.
- Prefer immutable updates and readonly data where practical.
- Use standalone components and route-level lazy loading for feature areas.
- Apply `ChangeDetectionStrategy.OnPush` to components unless a documented framework constraint requires otherwise.
- Avoid business logic, nested conditionals and function calls with side effects in templates.
- Use typed reactive forms or signal forms according to the approved Angular form approach; validate on both client and server.
- Do not store access tokens, refresh tokens or secrets in localStorage/sessionStorage. Follow the approved authentication design.

### 4.6 Routing, UX and accessibility

- Lazy-load feature routes.
- Keep route guards as client-side navigation controls only; backend authorization remains mandatory.
- Handle deep links, not-found routes, loading and navigation errors.
- Build responsive layouts for mobile, tablet and desktop.
- Support keyboard navigation, visible focus, semantic HTML, accessible names, labels, error associations and sufficient contrast.
- Do not communicate status using color alone.
- Respect reduced-motion preferences.
- Avoid disabling browser-native accessibility behaviors without a tested replacement.

### 4.7 Frontend testing

- **Unit tests:** pure utilities, validators, computed state and component behavior.
- **Service tests:** HTTP requests, mapping, error handling and retry/cancellation behavior.
- **Component tests:** inputs, outputs, accessibility and state rendering.
- **Route tests:** lazy loading, guards and navigation outcomes.
- **Browser E2E:** critical workflows, responsive behavior and backend integration against real contracts.
- Test loading, empty, success, validation, unauthorized, forbidden, conflict, server-error, offline and retry states.
- Prefer role/label-based selectors and user-visible behavior over brittle CSS selectors.
- Do not make E2E tests pass by intercepting every API and replacing the backend with mocks. Use mocks only for isolated UI tests or explicitly documented failure scenarios.

## 5. API, event and data documentation

Every service must maintain:

- `README.md`: responsibility, local run/test commands, configuration, dependencies, health checks, data ownership, API/event links and operational notes.
- OpenAPI contract: endpoints, schemas, validation, authentication, authorization, error responses, idempotency and examples.
- Event contracts: versioned schemas, producer/consumer ownership, routing, compatibility policy and examples.
- Database documentation: ownership, migration order, constraints, indexes, retention and recovery considerations.
- ADRs: significant choices, alternatives, consequences, status and date.
- Runbooks: startup/shutdown, health checks, common failure modes, retries/DLQ, backup/restore and safe recovery.

Frontend must maintain:

- App README: prerequisites, scripts, environment configuration, build/test and local run instructions.
- Feature-level README only when the feature has non-obvious setup, workflow or contract dependencies.
- Approved UX/state specifications and links to the relevant OpenAPI contracts.
- Shared design tokens and component usage documentation where shared UI is introduced.

Do not duplicate the full contract in multiple documents. Link to the canonical source and keep examples synchronized.

## 6. Code review and definition of done

A change is ready for review only when:

- It implements an approved requirement and stays within its service/feature boundary.
- Names and responsibilities are clear; no unnecessary abstraction or duplicated rule is introduced.
- Input validation, authorization and failure behavior are explicit.
- API/event/database contracts and docs are updated when behavior changes.
- Unit, integration, contract, security and E2E tests are added at the appropriate levels.
- Formatting, static analysis, build and relevant test suites pass.
- No secrets, tokens, personal data or sensitive financial data are committed or logged.
- Migrations are forward-safe and tested against the supported baseline.
- Accessibility and responsive states are covered for user-facing changes.
- The PR description reports actual commands/results and known limitations.

A green build is necessary but does not by itself establish security, operational or production readiness.

## 7. Enforcement and rollout

- Apply these standards to all new Phase 2 code from the first commit.
- Before enabling strict automated rules repository-wide, inspect the existing toolchain and choose compatible formatter, static-analysis, lint and test tools. Pin versions and run them in CI.
- Add enforcement incrementally: formatting and compiler strictness first, then Java static analysis/architecture rules, Angular lint/accessibility checks, contract validation and test coverage thresholds.
- Do not introduce arbitrary coverage percentages or quality gates without agreeing what they measure and validating that the checks are stable.
- Existing code should be brought into compliance when materially changed; avoid unrelated mass rewrites.

## 8. Current implementation status

These are standards for future development, not claims that all patterns already exist in the repository:

- Backend currently contains the parent-only Maven foundation; no production Identity or Workspace service is claimed.
- Frontend currently contains the minimal Angular shell/router foundation. Strict TypeScript mode is enabled. Feature services, signals-based application state and business journeys will be introduced with approved Phase 2 UX/API contracts.
- The backend service layout and Java naming conventions are already separately documented; this document consolidates cross-stack engineering expectations.
- No formatter, linter or architecture-test suite is claimed until it is added and verified in CI.

## 9. Related standards

- [Product Architecture Blueprint](../architecture/FinSight_Product_Architecture_Blueprint.md)
- [Backend Module and Java Naming Conventions](../architecture/BACKEND-MODULE-AND-JAVA-NAMING-CONVENTIONS.md)
- [Platform Observability Conventions](../architecture/PLATFORM-OBSERVABILITY-CONVENTIONS.md)
- [Phase 2 Identity/Workspace Contract Gate Matrix](../architecture/PHASE-2-IDENTITY-WORKSPACE-GATE-MATRIX.md)
- [Local Development Setup](../LOCAL-DEVELOPMENT-SETUP.md)
