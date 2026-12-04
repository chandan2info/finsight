# FinSight Platform Observability Conventions

**Status:** Foundation convention for future services; runtime implementation is deferred until the first approved runnable service.  
**Date:** 4 December 2026  
**Applies to:** API Gateway and independently deployable backend microservices.

## 1. Purpose and scope

This document defines the minimum cross-service health, logging, correlation and tracing conventions for FinSight. It does not create a runnable service, add business metrics, choose a production telemetry vendor, or claim that observability is already wired into an application runtime.

The approved architecture requires correlation IDs and distributed tracing and selects OpenTelemetry-based observability. The isolated compatibility spike demonstrated OTLP/HTTP protobuf export with OpenTelemetry 1.68.0 in CI; that is compatibility evidence, not production instrumentation or deployment validation.

## 2. Health and readiness

Future Spring Boot services should expose the standard Spring Boot Actuator health groups:

- `/actuator/health/liveness`: process-level liveness only. It must not fail merely because a remote dependency is unavailable.
- `/actuator/health/readiness`: whether this service instance can safely receive its intended traffic. Include only dependencies whose unavailability makes the service unable to serve that traffic.
- `/actuator/health`: aggregate health for authorised operational probes; do not expose detailed dependency or environment information publicly.

Rules:
- Keep health responses minimal; never return credentials, connection strings, tokens, SQL, stack traces or personal/financial data.
- Configure probe exposure and network access explicitly at the service/deployment boundary.
- Do not treat a green liveness probe as business readiness.
- Do not add speculative health endpoints to the parent-only Maven project. Implement and test probes when the first actual service module is approved.

## 3. Structured application logging

Use structured JSON logs in deployed services. Each record should include, where available:

| Field | Meaning |
|---|---|
| `timestamp` | UTC event time |
| `severity` | Standard severity level |
| `service.name` | Stable service identifier |
| `service.version` | Deployed build/version |
| `environment` | Deployment environment |
| `message` | Concise, non-sensitive event description |
| `trace_id` / `span_id` | OpenTelemetry trace context when present |
| `correlation_id` | Application workflow correlation identifier |
| `event.name` | Stable event/action name where useful |
| `error.code` | Sanitised stable error code; never raw secrets or user input |

Rules:
- Use consistent field names and UTC timestamps across services.
- Log state transitions and operational outcomes, not entire request/response bodies.
- Never log passwords, verification/setup/access/refresh tokens, cookie values, API keys, database credentials, raw financial records, bank identifiers or unnecessary personal data.
- Sanitize untrusted values to prevent log injection.
- Stack traces belong only in protected operational logs and must not be returned in API errors.
- Avoid high-cardinality metric labels and do not turn user/workspace IDs into metric dimensions.

## 4. Correlation and trace propagation

- Use W3C Trace Context (`traceparent` and `tracestate`) for distributed trace propagation.
- Maintain an application `correlation_id` for a business workflow; propagate the same value across synchronous calls and asynchronous events.
- At a trusted ingress boundary, accept a valid trace context or create a new trace. Validate and bound any application correlation identifier supplied by a caller; otherwise generate one.
- Include the correlation identifier in structured logs and versioned event envelopes where the event contract requires it.
- Do not use trace or correlation identifiers as authentication, authorisation, idempotency or tenant-isolation proof.
- Do not place secrets or personal/financial data in trace baggage, span names, span attributes or exception messages.
- For message processing, extract the trace context from message headers and preserve the workflow correlation identifier in the event envelope. A consumer starts a processing span and records the event identity as a non-sensitive attribute.

## 5. OpenTelemetry configuration

- Use the Spring Boot-managed Micrometer/OpenTelemetry integration appropriate to the approved Spring Boot baseline; do not independently override managed versions without an approved compatibility decision.
- Configure OTLP exporter endpoint, protocol, authentication and sampling through environment-specific configuration or secret management, never hardcoded source values.
- Keep local development export optional; absence of an OTLP collector must not prevent a service from starting unless that deployment explicitly requires telemetry.
- Instrument inbound HTTP, outbound HTTP, database and messaging boundaries using supported instrumentation.
- Define production sampling, retention, access control, alerting and collector topology in the deployment/operations gate; this document does not set those values.
- Verify export with a local receiver in CI or integration tests and verify that sensitive attributes are absent.

## 6. Foundation evidence and deferred work

Verified:
- The isolated compatibility workflow successfully exported OTLP/HTTP protobuf to a local receiver in CI run `47300369620`.
- The Phase 1 foundation CI run `47373997733` passed backend, frontend, hygiene and Docker Compose infrastructure jobs, including PostgreSQL/RabbitMQ readiness and restart recovery.

Not yet implemented or claimed:
- No production API Gateway or business service exists in the Phase 1 parent-only backend.
- No application runtime currently emits the structured log schema above.
- No service health/readiness endpoint or cross-service trace propagation has been implemented in a production service.
- No production collector, telemetry backend, sampling policy, alerting, retention or access-control configuration has been selected or deployed.

The first approved runnable service must add executable health/logging/tracing configuration and automated tests against these conventions before it is considered operationally ready.
