# Backend Module and Java Naming Conventions

**Status:** Approved implementation convention for the Phase 1 backend foundation  
**Applies to:** FinSight Java/Spring Boot microservices and shared technical libraries  
**Architecture:** Independently deployable microservices; domain-driven design with hexagonal architecture

## 1. Repository layout

```text
backend/
├── pom.xml                         # Maven parent; no generic runnable application
├── services/                       # Independently deployable business services
│   ├── identity-service/
│   ├── workspace-service/
│   ├── financial-account-service/
│   ├── transaction-service/
│   ├── investment-service/
│   ├── analytics-service/
│   └── notification-service/
└── libraries/                      # Reusable technical capabilities only
    ├── security-starter/
    ├── observability/
    ├── messaging-starter/
    └── test-support/
```

The list illustrates the approved service boundaries and naming style; it does not authorize creating empty modules. Add a service only when its contract, ownership, API/event boundaries, data ownership and implementation entry gates are approved. Each service must build, test, package and deploy independently.

Do not create a generic `platform-runtime`, `core-service`, `common-service` or umbrella business application. The Maven parent is not a deployable service. An API gateway, if/when approved for implementation, is a distinct edge component with an explicit routing/security responsibility; it is not a renamed platform runtime.

## 2. Maven artifact and directory names

- Use lowercase kebab-case for service directories and Maven artifact IDs: `identity-service`, `transaction-service`.
- Use lowercase kebab-case for technical libraries with a clear capability suffix where appropriate: `security-starter`, `test-support`.
- Maven coordinates use group ID `com.finsight`; each service has a unique artifact ID and independently managed versioning policy.
- Keep the root artifact as `finsight-backend` with `pom` packaging.
- Avoid vague names such as `platform-runtime`, `base-module`, `common`, `utils` or `helpers` unless a narrowly defined, reviewed technical purpose justifies them.

## 3. Java package roots

Use a service-specific package root, not a shared `com.finsight.platform` package:

| Module | Package root |
|---|---|
| identity-service | `com.finsight.identity` |
| workspace-service | `com.finsight.workspace` |
| financial-account-service | `com.finsight.financialaccount` |
| transaction-service | `com.finsight.transaction` |
| investment-service | `com.finsight.investment` |
| analytics-service | `com.finsight.analytics` |
| notification-service | `com.finsight.notification` |

Java package names are lowercase. Do not use hyphens, underscores, Java keywords, or generic cross-service package roots.

## 4. Internal package architecture

Use the following as a starting structure inside each service. Add packages only when they contain real code; do not create empty package trees.

```text
com.finsight.identity
├── api
│   └── rest
│       ├── controller
│       ├── request
│       ├── response
│       └── mapper
├── application
│   ├── command
│   ├── query
│   ├── usecase
│   └── port
│       ├── in
│       └── out
├── domain
│   ├── model
│   ├── event
│   ├── exception
│   ├── repository
│   └── service
├── infrastructure
│   ├── persistence
│   │   ├── entity
│   │   ├── repository
│   │   └── mapper
│   ├── messaging
│   │   ├── publisher
│   │   └── consumer
│   ├── security
│   └── configuration
└── IdentityServiceApplication.java
```

Dependency direction: API and infrastructure adapt the application/domain; domain remains independent of Spring, persistence, transport and vendor frameworks. Application use cases coordinate domain behavior through ports. Infrastructure implements outbound ports.

## 5. Java type and method naming

- Types: PascalCase and meaningful domain/role names, e.g. `UserController`, `RegisterUserUseCase`, `UserRepository`, `JpaUserRepositoryAdapter`.
- Interfaces: name by capability/contract (`UserRepository`, `EmailVerificationSender`); do not mechanically prefix every interface with `I`.
- Implementations: identify the technology or role (`JpaUserRepositoryAdapter`, `RabbitMqEventPublisher`).
- REST DTOs: `RegisterUserRequest`, `UserResponse`; do not expose persistence entities as API contracts.
- Persistence models: suffix `Entity` where they are ORM-specific (`UserEntity`); map explicitly to domain models.
- Configuration: `SecurityConfiguration`, `RabbitMqConfiguration`; avoid broad `Config` names.
- Methods and fields: lowerCamelCase, verbs for actions, precise domain terms.
- Tests: `RegisterUserUseCaseTest`, `UserControllerTest`; test behavior, not vague implementation details.

Avoid `CommonService`, `BaseManager`, `Helper`, `Utility`, `DataProcessor`, `GeneralRepository`, `Misc` and unexplained abbreviations.

## 6. Events and messaging

- Event type names describe completed facts in past tense: `UserEmailVerified`, `WorkspaceCreated`.
- Keep the version in the event contract/routing convention, e.g. `UserEmailVerified.v1`; do not encode transport-specific details in domain event names.
- Use explicit publisher/consumer roles and service-owned queue configuration. Preserve the approved event envelope, outbox/inbox, idempotency, retry and DLQ decisions.
- Do not share persistence entities or repositories between services. Share versioned contracts, not service internals.

## 7. Service ownership and boundaries

- Each service owns its domain logic, database schema/database credentials, migrations, API and event production/consumption.
- Cross-service synchronous calls use published APIs; asynchronous integration uses approved versioned events.
- No cross-service database access or foreign keys.
- Shared libraries are for cross-cutting technical mechanisms only; business rules stay in the owning service.
- Do not create a shared domain model library that couples independently deployable services.

## 8. Current foundation state

The foundation branch intentionally contains only the Maven parent under `backend/`. The first real service should be introduced only after the relevant implementation gate is satisfied. This is a deliberate microservices-ready structure, not a move to a monolith or a change to the approved architecture.
