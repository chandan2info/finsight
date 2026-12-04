# WP-03 Compatibility Spike (non-production)

This isolated proof project validates a conservative, explicitly pinned candidate stack for FinSight. It is not a production service template.

## Candidate matrix under test

- Java 25 LTS.
- Spring Boot 4.1.3 with Spring Cloud 2025.1.2 / Gateway 5.0.2.
- Maven 3.10.2 with Maven Wrapper.
- Angular 22.2.7 packages, TypeScript 6.0.3, RxJS 7.8.2.
- Node.js 24.15.0.
- PostgreSQL 17.12.
- RabbitMQ 4.4; Spring Boot 4.1.3 `spring-boot-starter-amqp` exercises classic AMQP 0.9.1.
- Flyway via the Spring Boot Flyway starter and PostgreSQL database module.
- Playwright 1.57.0.

This is a selective maturity strategy, not a blanket downgrade. Java 25 and Node 24 are retained. RabbitMQ 4.4 is retained because its support horizon is longer than 4.3. Angular remains on supported major 22 but uses stable 22.2 patch line. PostgreSQL moves to mature 17. Spring Boot / Spring Cloud move together to the previous compatible GA train.

## CI checks

Backend: Java 25, Maven 3.10.2, Spring Boot 4.1.3 startup/health, Spring Cloud 2025.1.2 Gateway route, PostgreSQL 17.12 Flyway migration, RabbitMQ 4.4 publish/consume.

Frontend: Node 24.15.0, Angular 22.2.7 / TypeScript 6.0.3 production build, Playwright 1.57.0 Chromium smoke test.

## Reproducibility gates

- Exact direct dependency versions are pinned.
- The workflow generates the npm lockfile, commits it to the same PR branch, then runs `npm ci` against that committed lockfile. The lockfile must be reviewed as part of this spike.
- Maven Wrapper distribution is pinned and exercised.
- Prefer immutable container image digests before production.

## Limitations

The main compatibility slice does not validate authentication, JWT policy, rate limiting, TLS, production topology, resilience, load, or deployment. Separate Testcontainers 2.x and OpenTelemetry OTLP export probes are added as additional CI jobs; their results must be reported independently. A passing run is evidence only for this slice, not production approval.
