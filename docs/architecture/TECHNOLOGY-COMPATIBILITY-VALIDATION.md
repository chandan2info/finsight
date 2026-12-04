# FinSight Technology Compatibility Assessment

**Date:** 4 December 2026  
**Scope:** WP-03 — official support and ecosystem compatibility review  
**Status:** Documentation review completed; executable integration spike not yet run  
**Baseline:** Proposed versions in Blueprint §24.5 remain candidates, not locked decisions.

## 1. Executive result

The proposed stack is **partially supported but not yet validated as a complete compatible matrix**.

- Java 25 + Spring Boot 4.2.0 + Maven 3.10.2: official minimum/runtime requirements are compatible.
- Angular 22 + TypeScript 6.0 + Node 24.15+: official Angular compatibility range aligns. The currently inspected environment's Node 22.16.0 does not meet Angular 22's Node 22 minimum patch.
- PostgreSQL 18 + Flyway: Flyway's current PostgreSQL database page explicitly lists PostgreSQL 18 as verified.
- RabbitMQ 4.x + Spring AMQP 4.2: Spring Boot 4.2 manages Spring AMQP 4.2.0; RabbitMQ's Java client support table includes Java 25. Spring Boot 4.2 changed the RabbitMQ starter names and migration needs attention.
- Spring Cloud Gateway: **official compatibility gate resolved**. Spring Cloud 2026.0.0 (GA, released 20 November 2026) is based on Spring Boot 4.2.0 and includes Spring Cloud Gateway 5.1.0. The official train reference reports Supported Boot Version 4.2.0.
- Testcontainers 2.x: current release line has breaking artifact/package changes. Docker is unavailable in the inspected environment, so no container-backed test could be executed.
- Playwright: supported Node lines include 22, 24 and 26; use a supported current patch. Browser installation and E2E execution remain untested.

**Decision:** Do not lock the complete technology matrix yet. Keep Spring Cloud Gateway explicitly provisional pending a compatible GA release train or an approved alternative. Do not claim an end-to-end compatibility spike has passed.

## 2. Detailed assessment

| Component | Proposed baseline | Official evidence | Assessment |
|---|---|---|---|
| Java | 25 LTS | Oracle identifies Java 25 as the current LTS release. Spring Boot 4.2.0 supports Java 17 through 27. | Supported by Spring Boot; candidate is reasonable. |
| Spring Boot | 4.2.0 | Official system requirements show Java 17 minimum, through Java 27, Spring Framework 7.1.0+, Maven 3.6.3+. | GA release and requirements verified. |
| Maven | 3.10.2 + Wrapper | Apache lists 3.10.2 as current GA Maven 3 line; it requires Java 8+. | Meets Spring Boot's Maven 3.6.3+ requirement. Wrapper still needs to be added and exercised in the repo. |
| Angular | 22.x | Angular compatibility table lists Node ^22.22.3, ^24.15.0 or ^26.0.0; TypeScript >=6.0.0 <6.1.0; RxJS ^6.5.3 or ^7.4.0. | Version family aligns, with patch-level Node requirement. |
| Node.js | 24.x | Angular 22 accepts Node ^24.15.0. Playwright supports latest 22.x, 24.x or 26.x. | Pin a current Node 24 patch at or above 24.15.0. |
| TypeScript | 6.0.x | Angular 22 requires >=6.0.0 <6.1.0. | Compatible range confirmed. |
| PostgreSQL | 18.x | Flyway PostgreSQL database reference lists PostgreSQL 18 as verified. | Database version is within Flyway's documented verified set. |
| PostgreSQL JDBC | 42.7.15 (current at review) | pgJDBC official site lists 42.7.15, released 23 November 2026. | Candidate driver identified; must be exercised with chosen Java/PostgreSQL versions. |
| Flyway | Current compatible release + PostgreSQL module | Flyway requires the separate flyway-database-postgresql module for PostgreSQL support; PostgreSQL 18 is listed as verified. | Use matching Flyway core and database module versions. Exact Boot-managed dependency integration needs a build test. |
| RabbitMQ | 4.x (4.4.x candidate) | RabbitMQ Java library support table includes Java 25 for AMQP 0.9.1 and AMQP 1.0 clients. | Broker/client Java baseline is supported in principle; broker/container integration still untested. |
| Spring AMQP | 4.2.0 via Boot 4.2.0 dependency management | Spring Boot 4.2.0 dependency coordinates list Spring AMQP 4.2.0. | Version alignment exists. Follow Boot 4.2 starter migration details below. |
| Spring Cloud Gateway | Spring Cloud 2026.0.0 / Gateway 5.1.0 | Spring Cloud 2026.0.0 GA is based on Spring Boot 4.2.0 and includes Gateway 5.1.0. | Official release-train compatibility confirmed; runtime route/security integration still needs the executable spike. |
| Testcontainers | 2.x candidate | Testcontainers 2.0.0 release notes document artifact and package changes; PostgreSQL module is available. | API/dependency migration needs a proof build. Requires Docker for container-backed tests. |
| Playwright | Current supported release | Official Playwright docs support latest Node 22.x, 24.x or 26.x. | Node line compatible; browser setup/E2E not executed. |

## 3. Spring Boot 4.2 RabbitMQ migration note

Spring Boot 4.2 distinguishes AMQP 1.0 and RabbitMQ AMQP 0.9.1 starters:

- spring-boot-starter-rabbitmq: RabbitMQ-specific AMQP 0.9.1, the established and feature-rich integration.
- spring-boot-starter-amqp-rabbitmq: RabbitMQ-specific AMQP 1.0.
- spring-boot-starter-amqp: generic AMQP 1.0.

FinSight's RabbitMQ 4.x event-broker direction currently aligns most naturally with the established AMQP 0.9.1 integration unless a deliberate AMQP 1.0 decision is made. Do not blindly carry forward the pre-4.2 spring-boot-starter-amqp dependency name. Confirm the chosen protocol and starter in the implementation spike.

## 4. Spring Cloud Gateway compatibility — resolved at source level

Spring Cloud 2026.0.0 (Paddington) was released as GA on 20 November 2026. Its official release announcement states that the train is based on Spring Boot 4.2.0 and lists Spring Cloud Gateway 5.1.0 among its projects. The current train reference reports Supported Boot Version: 4.2.0.

Therefore:
1. The prior concern that no GA Spring Cloud train mapped to Spring Boot 4.2.0 is superseded by the 2026.0.0 GA release.
2. Keep Spring Boot 4.2.0 and use the Spring Cloud 2026.0.0 BOM for Spring Cloud components.
3. Spring Cloud Gateway 5.1.0 is now a compatible candidate at the official release-train level.
4. The gateway still requires a real build and startup/routing/security integration test before the complete matrix can be declared executable-validated.

Official evidence:
- https://spring.io/blog/2026/11/20/spring-cloud-2026-0-0-has-been-released/
- https://docs.spring.io/spring-cloud-release/reference/index.html
- https://github.com/spring-cloud/spring-cloud-release/releases

## 5. Environment inspected for this assessment

Commands executed in the available working environment on 4 December 2026:

| Tool | Observed version/status | Consequence |
|---|---|---|
| Java | OpenJDK 21.0.12.1 | Does not reproduce the proposed Java 25 baseline. |
| Maven | Not installed | No Maven Wrapper/build execution possible in this environment yet. |
| Node.js | v22.16.0 | Below Angular 22's accepted Node 22 patch floor (^22.22.3). |
| npm | 10.9.2 | Available, but no Angular app exists to install/build. |
| Docker | Not installed | Testcontainers and Docker Compose integration tests cannot run here. |
| Git | 2.47.3 | Available. |

This environment check is not a substitute for a reproducible project build.

## 6. Executable validation status

No application code or service POM/package manifests currently exist in the repository. The repository remains a planning/documentation baseline.

| Validation | Status | Reason |
|---|---|---|
| Java 25 + Spring Boot 4.2 Maven compile | Not run | Java 25 and Maven Wrapper/project not provisioned. |
| Angular 22 install/build/test | Not run | No frontend project; Node patch below minimum. |
| PostgreSQL 18 + Flyway migration | Not run | No service schema/project or PostgreSQL runtime. |
| RabbitMQ 4.x + Spring AMQP integration | Not run | No service implementation or broker runtime. |
| Spring Cloud Gateway application context/startup | Not run | GA compatibility mapping not published in reviewed official table. |
| Testcontainers PostgreSQL/RabbitMQ tests | Not run | Docker unavailable and no test project. |
| Playwright browser E2E | Not run | No frontend application or test project. |

**Result:** Official documentation review only. No successful build, integration test, benchmark, deployment test or end-to-end test is claimed.

## 7. Recommended next technical actions

1. Retain Java 25, Spring Boot 4.2.0, Maven 3.10.2 Wrapper, Spring Cloud 2026.0.0 / Gateway 5.1.0, Angular 22, Node 24.15+, TypeScript 6.0, PostgreSQL 18, Flyway, RabbitMQ 4.x and Spring AMQP 4.2 as the leading candidate matrix; do not mark the complete stack locked until the executable spike passes.
2. Run a real Spring Cloud Gateway 5.1.0 startup, routing, forwarded-header, authentication and rate-limit proof with Boot 4.2.0.
3. Decide AMQP 0.9.1 versus AMQP 1.0 deliberately; for the current RabbitMQ event-broker plan, evaluate spring-boot-starter-rabbitmq first.
4. Provision a reproducible developer/CI environment with JDK 25, Maven Wrapper, Node 24.15+, Docker and pinned PostgreSQL/RabbitMQ images.
5. Build a minimal compatibility spike with one representative Spring Boot service, PostgreSQL/Flyway migration, RabbitMQ producer/consumer, Angular build and Playwright smoke test. Pin all exact patch versions and record test output.
6. Only lock the technology matrix after that spike passes and the gateway decision is resolved.

## 8. Official references

- Angular version compatibility: https://angular.dev/reference/versions
- Spring Boot 4.2 system requirements: https://docs.spring.io/spring-boot/system-requirements.html
- Spring Cloud 2026.0.0 GA announcement: https://spring.io/blog/2026/11/20/spring-cloud-2026-0-0-has-been-released/
- Spring Cloud train reference: https://docs.spring.io/spring-cloud-release/reference/index.html
- Spring Cloud compatibility table: https://spring.io/projects/spring-cloud/
- Spring Boot AMQP reference: https://docs.spring.io/spring-boot/reference/messaging/amqp.html
- Spring Boot 4.2 release notes: https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.2-Release-Notes
- Spring Boot managed dependency coordinates: https://docs.spring.io/spring-boot/appendix/dependency-versions/coordinates.html
- Spring AMQP 4.2.0 release: https://spring.io/blog/2026/11/19/spring-amqp-4-2-0-available/
- Flyway PostgreSQL database support: https://documentation.red-gate.com/flyway/reference/database-driver-reference/postgresql-database
- pgJDBC releases: https://jdbc.postgresql.org/
- RabbitMQ Java client compatibility: https://www.rabbitmq.com/client-libraries/java-versions
- Apache Maven release history: https://maven.apache.org/docs/history
- Testcontainers Java releases: https://github.com/testcontainers/testcontainers-java/releases
- Playwright installation/system requirements: https://playwright.dev/docs/intro
- Oracle Java SE support roadmap: https://www.oracle.com/java/technologies/java-se-support-roadmap.html

## 9. Conclusion

WP-03 is complete as an **official-source compatibility assessment**, not as an executable compatibility spike. The Spring Cloud Gateway compatibility concern is resolved at the official release-train level by Spring Cloud 2026.0.0 GA / Gateway 5.1.0 for Spring Boot 4.2.0. The remaining gap is execution: this environment lacks JDK 25, Maven and Docker, and no application project exists. Prepare the reproducible spike in a suitable developer/CI environment before locking exact technology versions or creating production service scaffolding.
