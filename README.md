# FinSight

FinSight is a complete financial intelligence platform. This repository is the approved monorepo source of truth.

## Phase 1 foundation (in progress)

### Prerequisites
- Java 25
- Node.js 24.15.0 and npm
- Docker Engine / Docker Desktop with Compose

### Backend
```sh
./backend/mvnw -B -ntp -f backend/pom.xml verify
```

The initial `platform-runtime` module is infrastructure-only. It provides the application runtime baseline and does not implement product or financial workflows.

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
docker compose -f infrastructure/compose.yaml up -d
docker compose -f infrastructure/compose.yaml ps
```

Stop services with `docker compose -f infrastructure/compose.yaml down`. To erase local data, use `down -v`.

### Scope guard
Identity/Workspace business flows, financial APIs, production schemas, event topology, data ingestion, calculations, AI and cloud deployment remain outside this foundation change. They require their own approved contracts/design gates.
