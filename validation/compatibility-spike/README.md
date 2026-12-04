# WP-03 Compatibility Spike (non-production)

This folder is an isolated proof project for the technology candidates in the FinSight architecture blueprint. It is not a production service template and must not be copied into production without a separate architecture and security review.

## What the CI workflow checks

### Backend job
- Java 25 and Maven 3.10.2 in a pinned Maven/Eclipse Temurin container.
- Generates and executes Maven Wrapper pinned to Maven 3.10.2.
- Spring Boot 4.2.0 application startup.
- Spring Cloud 2026.0.0 BOM and Gateway 5.1.0 route registration.
- Gateway health endpoint responds successfully.
- PostgreSQL 18 starts as an ephemeral GitHub Actions service.
- Flyway applies the versioned SQL migration.
- RabbitMQ 4.4 starts as an ephemeral GitHub Actions service.
- Spring AMQP sends and receives a message using the RabbitMQ 0.9.1 integration.

### Frontend job
- Node 24.15.0.
- Angular 22.3.2 and TypeScript 6.0.0 dependency install and production build.
- Playwright 1.57.0 runs a Chromium smoke test against the built Angular page.

## Run

Open GitHub Actions → **WP-03 Compatibility Spike** → **Run workflow**, or open/update a pull request that changes files in this spike or its workflow.

## Important limitations

- The workflow tests a small representative application only; it does not validate every production concern.
- It does not validate authentication, gateway JWT policy, rate limiting, TLS, production topology, resilience, load, observability export, or deployment.
- PostgreSQL and RabbitMQ credentials are disposable CI-only values.
- No production database, secrets, account data, or cloud resource is accessed.
- The CI Maven wrapper is generated during the run and exercised; this spike does not yet establish the repository-wide Maven parent or service module layout.
- A passing run is evidence for this selected compatibility slice, not approval to lock all technology patch versions or start full implementation.

## Expected output

A successful workflow has two green jobs: backend integration smoke tests and frontend build/browser smoke test. If a job fails, inspect the exact GitHub Actions log and fix only the failure within this isolated scope.
