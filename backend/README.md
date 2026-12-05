# FinSight Backend

FinSight backend is a domain-oriented microservices monorepo using Java and Spring Boot. Each business service owns its domain logic, database, migrations, APIs and event lifecycle and is independently buildable and deployable.

## Current foundation state

The root Maven project is currently a parent-only build. It centralizes dependency and plugin management; it is not a runnable application. No placeholder business services are included.

Run the current backend foundation verification from the repository root:

```sh
./backend/mvnw -B -ntp -f backend/pom.xml verify
```

## Target module layout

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

This is an approved target layout, not a request to create empty modules. Introduce each service only after its implementation contracts and gate are approved. Shared libraries are for stable cross-cutting technical capabilities only; they must not contain shared business rules or persistence ownership.

## Required engineering references

- [Project-wide Engineering Coding Standards](../docs/engineering/ENGINEERING-CODING-STANDARDS.md)
- [Backend Module and Java Naming Conventions](../docs/architecture/BACKEND-MODULE-AND-JAVA-NAMING-CONVENTIONS.md)
- [Product Architecture Blueprint](../docs/architecture/FinSight_Product_Architecture_Blueprint.md)
- [Platform Observability Conventions](../docs/architecture/PLATFORM-OBSERVABILITY-CONVENTIONS.md)
- [Phase 2 Identity/Workspace Contract Gate Matrix](../docs/architecture/PHASE-2-IDENTITY-WORKSPACE-GATE-MATRIX.md)

## Documentation required for each service

Every service must include a service-level `README.md` documenting its responsibility, data ownership, APIs/events, configuration, local run/build/test commands, health checks, dependencies, migration approach and operational recovery notes.

Public Java APIs, ports and non-obvious domain invariants must have useful Javadoc. OpenAPI, versioned event schemas, migration documentation and ADRs remain the canonical cross-service contracts; Javadoc does not replace them.

## Architecture constraints

- No cross-service database access, foreign keys or shared ORM entities.
- Domain code remains independent of Spring, persistence and messaging frameworks.
- API and infrastructure are adapters around application/domain behavior.
- Use constructor injection and explicit ports at real boundaries.
- Monetary calculations use `BigDecimal`, never binary floating-point types.
- Use transactional outbox/inbox and idempotent consumers for approved asynchronous workflows.
- Do not invent token TTLs, retention periods, security policy or operational thresholds in code; obtain explicit contract decisions first.
