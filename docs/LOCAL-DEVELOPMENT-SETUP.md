# FinSight — Local Development Environment Setup

**Audience:** Developers setting up FinSight on macOS (Apple Silicon or Intel)  
**Repository:** https://github.com/chandan2info/finsight  
**Current development branch:** `feature/phase-1-platform-foundation`  
**Last reviewed:** 4 December 2026

> **Current implementation boundary:** This guide sets up the Angular foundation and local infrastructure. The current backend is an intentionally parent-only Maven project. There is no runnable Spring Boot service, API Gateway, Identity service, Workspace service, or business API in this branch yet. PostgreSQL and RabbitMQ can be started locally, and the Maven parent build can be verified, but there is no backend application process to launch and no frontend-to-backend business flow to exercise. Do not interpret successful setup as a complete full-stack application.

## 1. What you will run locally

| Component | Local status | How to run |
|---|---|---|
| Angular web foundation | Available | Build and serve the static production output |
| Java/Maven backend foundation | Available as parent-only build | Run Maven Wrapper verification |
| PostgreSQL 17.12 | Available | Docker Compose |
| RabbitMQ 4.4.0 management image | Available | Docker Compose |
| Spring Boot microservices / API Gateway | Not implemented in this foundation branch | No application start command yet |
| End-to-end business workflows | Not implemented | No business E2E journey to run yet |

### Locked toolchain

Use the versions approved for this repository:

- Java JDK 25
- Node.js 24.15.0 and npm
- Maven 3.10.2 through the committed Maven Wrapper 3.3.4
- Angular 22.2.7
- TypeScript 6.0.3
- RxJS 7.8.2
- PostgreSQL 17.12
- RabbitMQ 4.4.x (Compose currently pins image tag 4.4.0)
- Docker Desktop with Docker Compose v2

Do not install a separate global Maven just for this project. Use `backend/mvnw`.

## 2. Install prerequisites on macOS

### 2.1 Xcode command-line tools

Open Terminal:

```bash
xcode-select --install
```

If macOS reports that the tools are already installed, continue.

### 2.2 Java 25

Install a JDK 25 distribution (for example, Temurin 25) using your preferred trusted distribution channel.

Verify:

```bash
java -version
javac -version
```

Both commands should report Java 25.

If multiple JDKs are installed, select Java 25 for the current Terminal session:

```bash
/usr/libexec/java_home -V
export JAVA_HOME=$(/usr/libexec/java_home -v 25)
export PATH="$JAVA_HOME/bin:$PATH"
java -version
```

To make this selection persistent for zsh, add the two `export` lines to `~/.zshrc`, then open a new Terminal window.

### 2.3 Node.js 24.15.0

Install Node.js 24.15.0 using a trusted Node version manager or the official Node.js distribution.

Verify:

```bash
node --version
npm --version
```

Expected Node version: `v24.15.0`.

If you use nvm and that exact version is available:

```bash
nvm install 24.15.0
nvm use 24.15.0
node --version
```

### 2.4 Docker Desktop

Install and open Docker Desktop for Mac. Wait until Docker reports that its engine is running.

Verify:

```bash
docker --version
docker compose version
docker info
```

The `docker info` command must complete successfully. If it cannot connect to the Docker daemon, open Docker Desktop and wait for startup before continuing.

## 3. Clone the repository and check out the development branch

The latest foundation work is on the feature branch below. It is not necessarily present on `master` until the pull request is reviewed and merged.

### Option A — HTTPS

```bash
git clone https://github.com/chandan2info/finsight.git
cd finsight
git fetch origin
git switch --track origin/feature/phase-1-platform-foundation
```

If Git says the local branch already exists, use:

```bash
git switch feature/phase-1-platform-foundation
git pull --ff-only
```

### Option B — SSH

Use this if your GitHub SSH key is already configured:

```bash
git clone git@github.com:chandan2info/finsight.git
cd finsight
git fetch origin
git switch --track origin/feature/phase-1-platform-foundation
```

### Verify the checkout

```bash
git remote -v
git branch --show-current
git status --short --branch
git log -1 --oneline
```

Expected branch:

```text
feature/phase-1-platform-foundation
```

The working tree should be clean before you begin. If you have local changes, do not overwrite or discard them just to follow this guide.

## 4. Configure local environment variables

Run these commands from the repository root:

```bash
cp .env.example .env
```

Open `.env` in your editor and replace the placeholder passwords with local-only values.

Example structure:

```dotenv
POSTGRES_DB=finsight
POSTGRES_USER=finsight_local
POSTGRES_PASSWORD=replace-with-a-local-password
POSTGRES_PORT=5432
RABBITMQ_USER=finsight_local
RABBITMQ_PASSWORD=replace-with-another-local-password
RABBITMQ_PORT=5672
RABBITMQ_MANAGEMENT_PORT=15672
```

Use different passwords for PostgreSQL and RabbitMQ. Keep `.env` local; never commit it. Do not reuse these development credentials in a shared, staging, or production environment.

Check that Git is not tracking your local environment file:

```bash
git check-ignore .env
git status --short
```

## 5. Start PostgreSQL and RabbitMQ

From the repository root:

```bash
docker compose -f infrastructure/compose.yaml config
docker compose -f infrastructure/compose.yaml up -d --wait
docker compose -f infrastructure/compose.yaml ps
```

Both services should show as running/healthy.

### PostgreSQL connection

- Host: `localhost`
- Port: `5432` (unless changed in `.env`)
- Database: value of `POSTGRES_DB` (default `finsight`)
- Username: value of `POSTGRES_USER` (default `finsight_local`)
- Password: value of `POSTGRES_PASSWORD`

Check readiness:

```bash
docker compose -f infrastructure/compose.yaml exec postgres pg_isready -U finsight_local -d finsight
```

If you changed the database or username in `.env`, use those values in the readiness command.

### RabbitMQ management console

Open:

- Management UI: http://localhost:15672
- AMQP endpoint: `amqp://localhost:5672`

Sign in using `RABBITMQ_USER` and `RABBITMQ_PASSWORD` from your local `.env` file. The default username in `.env.example` is `finsight_local`; the password should be the value you set.

Check broker readiness:

```bash
docker compose -f infrastructure/compose.yaml exec rabbitmq rabbitmq-diagnostics -q ping
```

These containers provide local infrastructure only. No FinSight application service is currently configured to connect to them.

## 6. Build and test the backend foundation

Run from the repository root:

```bash
./backend/mvnw -B -ntp -f backend/pom.xml verify
```

The Maven Wrapper downloads the pinned Maven distribution on first use. The wrapper configuration is committed under `backend/.mvn/wrapper/`.

This command verifies the current Maven parent project and its configuration. It does **not** start a server. The current `backend/pom.xml` has `<packaging>pom</packaging>` and does not declare a runnable Spring Boot application module.

Do not run `mvn spring-boot:run` expecting a backend endpoint from this branch; there is no application module to launch yet.

## 7. Install, build, and test the Angular frontend

Open a second Terminal window/tab, or continue from the repository root.

```bash
cd frontend/finsight-web
npm ci
npm run build
npm test
```

What these commands do:

- `npm ci` installs exactly the dependencies recorded in `package-lock.json`.
- `npm run build` runs the Angular production build.
- `npm test` runs the current Node test suite for the frontend foundation and routing setup.

Use `npm ci` for a reproducible setup. Avoid `npm install` unless you intentionally need to change dependencies and review the resulting lockfile changes.

## 8. Serve the built frontend locally

The current Angular project defines a build target but does not define an Angular CLI `serve` target. For a local browser preview, use the already-installed `http-server` development dependency.

From `frontend/finsight-web` after a successful build:

```bash
npx http-server dist/finsight-web/browser -a 127.0.0.1 -p 4200 -c-1
```

Open:

http://localhost:4200

Keep this Terminal process running while using the browser. Stop it with `Ctrl+C`.

If the output directory is not found, inspect the build output and `angular.json`; do not create an arbitrary directory. The expected output for the current Angular application builder is `dist/finsight-web/browser`.

This is a static preview of the built Angular shell, not a running backend-connected application. The default route shows the neutral platform landing shell. There are no login, registration, workspace provisioning, or financial feature journeys in this foundation.

## 9. Suggested local run order (quick reference)

Use three Terminal tabs:

### Terminal 1 — infrastructure

```bash
cd /path/to/finsight
docker compose -f infrastructure/compose.yaml up -d --wait
docker compose -f infrastructure/compose.yaml ps
```

### Terminal 2 — backend build verification

```bash
cd /path/to/finsight
./backend/mvnw -B -ntp -f backend/pom.xml verify
```

This is a build/verification command only. There is no backend server to keep running yet.

### Terminal 3 — frontend

```bash
cd /path/to/finsight/frontend/finsight-web
npm ci
npm run build
npm test
npx http-server dist/finsight-web/browser -a 127.0.0.1 -p 4200 -c-1
```

Then open http://localhost:4200.

## 10. Stop the local environment

Stop the frontend static server with `Ctrl+C`.

Stop PostgreSQL and RabbitMQ from the repository root:

```bash
docker compose -f infrastructure/compose.yaml down
```

This stops and removes the containers/network but preserves named data volumes.

### Destructive reset — deletes local database and broker data

Only when you intentionally want to erase all local PostgreSQL and RabbitMQ data:

```bash
docker compose -f infrastructure/compose.yaml down -v
```

Do not use `-v` for routine shutdown.

## 11. Troubleshooting

### Docker daemon is unavailable

- Open Docker Desktop.
- Wait until the engine is running.
- Retry `docker info`.
- Then retry the Compose command.

### Port 5432, 5672, or 15672 is already in use

Find the process using the port:

```bash
lsof -nP -iTCP:5432 -sTCP:LISTEN
lsof -nP -iTCP:5672 -sTCP:LISTEN
lsof -nP -iTCP:15672 -sTCP:LISTEN
```

Stop the conflicting local service if appropriate, or change the corresponding host port in `.env`. Do not change the container ports in the Compose file just to work around a host port conflict.

### Maven reports an incorrect Java version

```bash
/usr/libexec/java_home -V
export JAVA_HOME=$(/usr/libexec/java_home -v 25)
export PATH="$JAVA_HOME/bin:$PATH"
java -version
./backend/mvnw -version
```

### npm reports an unsupported Node version

```bash
node --version
```

Switch to Node 24.15.0 using your version manager, then rerun `npm ci`.

### Frontend build output is missing

Run:

```bash
cd frontend/finsight-web
npm ci
npm run build
find dist -maxdepth 4 -type f | head -50
```

Serve the actual browser output directory generated by the build.

### Compose containers fail to become healthy

Inspect:

```bash
docker compose -f infrastructure/compose.yaml ps
docker compose -f infrastructure/compose.yaml logs --tail=150 postgres
docker compose -f infrastructure/compose.yaml logs --tail=150 rabbitmq
```

Check that `.env` exists, required passwords are set, and host ports are available.

## 12. What “end-to-end local setup” means at this milestone

After completing this guide, you should be able to demonstrate:

- [ ] A clean checkout of the approved development branch.
- [ ] Java 25 and Node 24.15.0 selected in the local shell.
- [ ] Maven Wrapper backend parent verification succeeds.
- [ ] Angular dependencies install from the committed lockfile.
- [ ] Angular production build succeeds.
- [ ] Frontend foundation tests pass.
- [ ] PostgreSQL starts and passes its readiness check.
- [ ] RabbitMQ starts and passes its diagnostics check.
- [ ] Angular shell is viewable at `http://localhost:4200`.
- [ ] Infrastructure can be stopped without deleting local volumes.

**Not yet testable in this branch:** browser-to-API integration, backend API health endpoints, authentication, workspace provisioning, persistence through application services, and complete financial user journeys. Those require the approved Spring Boot microservice modules and their API/database contracts to be implemented.

## 13. Next backend/frontend integration milestone

When the relevant implementation gates are approved and service modules are added, extend this guide with:

1. Exact service module names and independent Maven commands.
2. Per-service local configuration and database ownership.
3. Flyway migration commands and clean-database verification.
4. API Gateway and service startup order.
5. RabbitMQ exchanges, queues, health checks and local event-flow verification.
6. Backend health/readiness URLs and API smoke-test commands.
7. Angular environment configuration and API base URL.
8. Authentication/session setup and browser-to-API verification.
9. Playwright E2E scenarios covering the approved user journeys.
10. A single documented local orchestration command only after the services and dependencies are genuinely runnable.

Do not add placeholder microservices or pretend endpoints to make the setup appear full-stack. Preserve the approved independently deployable microservices architecture and service-owned data boundaries.
