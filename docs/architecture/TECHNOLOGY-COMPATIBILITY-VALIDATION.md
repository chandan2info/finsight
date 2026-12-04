# FinSight Technology Compatibility Assessment

**Date:** 4 December 2026  
**Scope:** WP-03 — conservative baseline comparison and executable compatibility spike  
**Status:** Product-owner-approved technology baseline (4 December 2026); compatibility slice passed, broader production-readiness gates remain open  
**Decision state:** APPROVED AND LOCKED for Phase 1 scaffolding on 4 December 2026 by explicit product-owner approval. The listed versions/lines are the project baseline; changes require an explicit impact-reviewed decision. This lock does not certify production readiness.

## 1. Executive recommendation

Do not downgrade every component mechanically. Select a mature, supported release for each component, keep related frameworks on an officially compatible release train, and pin exact versions.

Approved and locked baseline:

- Java 25 LTS.
- Spring Boot 4.1.3.
- Spring Cloud 2025.1.2 / Gateway 5.0.2.
- Maven 3.10.2 with Maven Wrapper.
- Angular 22.2.7, TypeScript 6.0.3, RxJS 7.8.2.
- Node.js 24.15.0.
- PostgreSQL 17.12.
- RabbitMQ 4.4.x.
- Spring AMQP 4.1.3 using classic AMQP 0.9.1.
- Flyway via Spring Boot starter plus PostgreSQL module.
- Playwright 1.57.0.

This is a selective maturity strategy, not a blanket downgrade. Java 25 and Node 24 are retained. Angular remains on supported major 22 but uses stable 22.2 patch line instead of newly published 22.3. RabbitMQ 4.4 is retained because its support horizon is better than 4.3. PostgreSQL moves to mature 17. Spring Boot and Spring Cloud move together to a compatible previous GA train.

## 2. Comparison and rationale

| Component | Previous candidate | Revised candidate | Rationale |
|---|---|---|---|
| Java | 25 LTS | 25 LTS | Keep current LTS; no reason to step back solely for maturity. |
| Spring Boot | 4.2.0 | 4.1.3 | More patch exposure; official managed coordinates identify 4.1.3. |
| Spring Cloud / Gateway | 2026.0.0 / 5.1.0 | 2025.1.2 / 5.0.2 | Official train supports Boot 4.1.x from 2025.1.2. |
| Maven | 3.10.2 | 3.10.2 | Retain; use Wrapper and exact distribution pin. |
| Angular | 22.3.2 (unpublished) | 22.2.7 | Supported major 22, stable npm latest patch line shown at review. |
| Node.js | 24.15.0 | 24.15.0 | Retain supported Node 24 line; Angular 22 requires at least 24.15.0. |
| TypeScript | 6.0.0 | 6.0.3 | Angular 22 requires >=6.0.0 <6.1.0; TypeScript 6.0.3 is a published stable patch. |
| PostgreSQL | 18.x | 17.12 | Mature supported major; support through November 2029. |
| RabbitMQ | 4.4.x | 4.4.x | Retain 4.4; longer community-support horizon than 4.3. |
| Spring AMQP | 4.2.0 | 4.1.3 | Managed by Boot 4.1.3; classic AMQP 0.9.1 starter is `spring-boot-starter-amqp`. |
| Flyway | Current compatible | Boot-managed Flyway starter + PostgreSQL module | Avoid manually mismatched core/database module versions. |
| Playwright | 1.57.0 | 1.57.0 | Retain pinned version and matching browser image. |

## 3. Official compatibility evidence

- Angular's official compatibility table lists Angular 22 with Node `^22.22.3 || ^24.15.0 || ^26.0.0`, TypeScript `>=6.0.0 <6.1.0`, and RxJS `^6.5.3 || ^7.4.0`. Angular 21 is LTS, but moving to it would require TypeScript 5.9 and shorten the remaining support runway relative to Angular 22.
- Angular npm showed `@angular/build` 22.2.7 as stable `latest` at review. 22.3.0 is newly published; 22.3.2 was not published and caused CI install failure.
- Spring Cloud 2025.1.2 is GA and explicitly adds compatibility for Spring Boot 4.1.0; the official compatibility table identifies 2025.1.x as supporting Boot 4.0.x and 4.1.x. Gateway module is 5.0.2.
- Spring Boot 4.1.3 managed dependency coordinates show Boot 4.1.3 and Spring AMQP 4.1.3. Boot 4.1 uses `spring-boot-starter-amqp` for RabbitMQ AMQP 0.9.1; the starter name changes in Boot 4.2.
- PostgreSQL 17.12 is supported through 8 November 2029. PostgreSQL 18 is also supported; moving to 17 is a maturity preference, not a support requirement.
- RabbitMQ's published lifecycle table gives 4.4 a longer community-support horizon than 4.3. Retain 4.4 rather than mechanically downgrading it.
- These are source-level compatibility mappings. Runtime/build compatibility must be proven by this spike.

## 4. CI failures and corrective actions

The first GitHub Actions run identified two issues:

1. Frontend install failed because `@angular/build@22.3.2` was not published. The spike now pins Angular packages to 22.2.7.
2. Backend migration test failed because Flyway had not auto-configured/applied the migration. The POM now uses Spring Boot's Flyway starter with the PostgreSQL database module. The revised Boot 4.1.3 stack must prove migration execution.

CI run 47300369620 passed all four jobs: backend Java/Spring/Gateway/PostgreSQL/RabbitMQ integration; Angular 22.2.7 install/build and Playwright; Testcontainers 2.0.5 PostgreSQL start/query; and OpenTelemetry 1.68.0 OTLP/HTTP protobuf export. The workflow generated and committed `package-lock.json` (commit `df9a2ec8cd9bccc782a7c06b7752e2e9b804b3ce`) and then `npm ci` plus build and Playwright passed. The workflow has now been simplified to read-only permissions and `npm ci` directly from the committed lockfile; the clean final workflow rerun is pending.

## 5. Reproducibility controls

1. Commit `package-lock.json` and use `npm ci` directly; no CI write permissions or lockfile generation are needed.
2. Keep Angular framework, CLI, compiler CLI and build package on exactly the same published patch.
3. Pin Node, Java, Maven Wrapper, Playwright image and service container versions. Prefer immutable image digests for production pipelines.
4. Use Spring Boot and Spring Cloud BOMs; do not manually override managed Spring dependencies without an ADR.
5. Keep Flyway core and database support modules aligned through Boot dependency management.
6. Add dependency update automation with PRs and CI; never auto-merge major upgrades.
7. Run compatibility workflow on every dependency/workflow change.
8. Review security advisories and support lifecycle before each baseline upgrade.

## 6. Remaining production-readiness validation gates

- Gateway runtime route and health test.
- PostgreSQL 17.12 + Flyway migration.
- RabbitMQ 4.4 + Spring AMQP 4.1.3 publish/consume.
- Playwright browser smoke test.
- Testcontainers 2.0.5 PostgreSQL 17.12 start/query probe: passed in CI run 47300369620.
- OpenTelemetry 1.68.0 OTLP/HTTP protobuf export to a local receiver: passed in CI run 47300369620. Production security/resilience/load tests remain open.
- Final simplified read-only workflow using committed lockfile: passed in CI run 47300642537.

The product owner approved locking this matrix on 4 December 2026. Phase 1 must use these versions/lines in generated build files, wrappers, lockfiles and local infrastructure definitions. Any required deviation must be proposed with compatibility/security/support evidence and approved before changing the baseline.

A green CI run proves only this compatibility slice, not production readiness.

## 7. Official references

- Angular compatibility: https://angular.dev/reference/versions
- Angular release/support policy: https://angular.dev/reference/releases
- Angular Build npm package: https://www.npmjs.com/package/@angular/build
- Spring Boot 4.1 dependency coordinates: https://docs.spring.io/spring-boot/4.1/appendix/dependency-versions/coordinates.html
- Spring Boot 4.1 build starters: https://docs.spring.io/spring-boot/4.1/reference/using/build-systems.html
- Spring Cloud compatibility matrix: https://spring.io/projects/spring-cloud/
- Spring Cloud 2025.1.2 release: https://spring.io/blog/2026/06/11/spring-cloud-2025-1-2-aka-oakwood-has-been-released/
- PostgreSQL version support: https://www.postgresql.org/support/versioning/
- PostgreSQL 17.12 release: https://www.postgresql.org/docs/17/release-17-12.html
- RabbitMQ support timeline: https://www.rabbitmq.com/contact?tab=support-timelines
