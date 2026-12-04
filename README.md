# FinSight

FinSight is a complete financial intelligence platform. This repository is the approved monorepo source of truth.

## Phase 1 foundation (product-owner accepted; PR #7 remains open draft)

### Prerequisites
- Java 25
- Node.js 24.15.0 and npm
- Docker Engine / Docker Desktop with Compose

### Local developer setup

For the complete macOS setup, clean clone, environment configuration, PostgreSQL/RabbitMQ startup, backend verification, Angular build/test, and local frontend preview, follow the [Local Development Setup Guide](docs/LOCAL-DEVELOPMENT-SETUP.md).

### Backend
```sh
./backend/mvnw -B -ntp -f backend/pom.xml verify
```

The backend Maven project is currently a parent-only build: it centralizes the approved Java, Spring Boot, Spring Cloud and Maven plugin versions. No generic runtime application or placeholder business services are included. Independently deployable Spring Boot microservices will be added under `backend/services/` when their approved contracts and implementation scope enter development. Reusable technical modules belong under `backend/libraries/` and must not contain business ownership.

### Frontend
```sh
cd frontend/finsight-web
npm ci
npm run build
npm test
```

### Local dependencies
```sh
cp .env.example .env
# Replace the local-only placeholder passwords.
docker compose -f infrastructure/compose.yaml up -d --wait
docker compose -f infrastructure/compose.yaml ps
```

Stop services with `docker compose -f infrastructure/compose.yaml down`. To erase local data, use `down -v`.

### Scope guard
Identity/Workspace business flows, financial APIs, production schemas, event topology, data ingestion, calculations, AI and cloud deployment remain outside this foundation change. They require their own approved contracts/design gates.

## Architecture and engineering references

- [Local Development Setup Guide](docs/LOCAL-DEVELOPMENT-SETUP.md)
- [Phase 1 foundation acceptance baseline](docs/architecture/PHASE-1-FOUNDATION-IMPLEMENTATION-BASELINE.md)
- [Platform observability conventions](docs/architecture/PLATFORM-OBSERVABILITY-CONVENTIONS.md)
- [Backend module and Java naming conventions](docs/architecture/BACKEND-MODULE-AND-JAVA-NAMING-CONVENTIONS.md)
- [Project-wide backend and frontend coding standards](docs/engineering/ENGINEERING-CODING-STANDARDS.md)
- [Phase 2 Identity/Workspace contract gate matrix](docs/architecture/PHASE-2-IDENTITY-WORKSPACE-GATE-MATRIX.md)
- [Phase 2 Identity/Workspace API contract review](docs/architecture/PHASE-2-IDENTITY-WORKSPACE-API-CONTRACT-REVIEW.md)

### Backend developer guide

See [backend README](backend/README.md) for the current Maven foundation state, target microservice layout and service documentation requirements.

### Frontend foundation

The Angular foundation includes a minimal router with a neutral home route and a not-found fallback. Product journeys and authentication/workspace flows remain gated by their approved contracts and UX designs. See [frontend README](frontend/finsight-web/README.md).
