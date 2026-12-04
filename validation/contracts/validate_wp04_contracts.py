from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate


ROOT = Path(__file__).resolve().parents[2]
EVENT_DIR = ROOT / "contracts" / "events"
IDENTITY_DIR = EVENT_DIR / "identity-workspace-provisioning"
FORMAT_CHECKER = FormatChecker()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validator_for(path: Path) -> Draft202012Validator:
    schema = load_json(path)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FORMAT_CHECKER)


def assert_valid(validator: Draft202012Validator, instance: dict, label: str) -> None:
    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.path))
    assert not errors, f"{label}: " + "; ".join(error.message for error in errors)


def assert_invalid(validator: Draft202012Validator, instance: dict, label: str) -> None:
    assert list(validator.iter_errors(instance)), f"{label}: invalid fixture unexpectedly passed"


def main() -> None:
    envelope_path = EVENT_DIR / "common" / "event-envelope.v1.schema.json"
    payload_paths = {
        "UserEmailVerified.v1": IDENTITY_DIR / "user-email-verified.v1.schema.json",
        "WorkspaceCreated.v1": IDENTITY_DIR / "workspace-created.v1.schema.json",
        "PersonalWorkspaceProvisioned.v1": IDENTITY_DIR / "personal-workspace-provisioned.v1.schema.json",
    }
    envelope_validator = validator_for(envelope_path)
    payload_validators = {name: validator_for(path) for name, path in payload_paths.items()}

    valid_payloads = {
        "UserEmailVerified.v1": {
            "userId": "11111111-1111-4111-8111-111111111111",
            "verificationId": "22222222-2222-4222-8222-222222222222",
            "verifiedAt": "2026-12-04T10:00:00Z",
            "provisioningId": "33333333-3333-4333-8333-333333333333",
            "countryCode": "IN",
            "baseCurrency": "INR",
            "workspaceDisplayName": "Personal",
        },
        "WorkspaceCreated.v1": {
            "workspaceId": "44444444-4444-4444-8444-444444444444",
            "workspaceType": "PERSONAL",
            "ownerUserId": "11111111-1111-4111-8111-111111111111",
            "ownerMembershipId": "55555555-5555-4555-8555-555555555555",
            "createdAt": "2026-12-04T10:01:00Z",
            "provisioningId": "33333333-3333-4333-8333-333333333333",
        },
        "PersonalWorkspaceProvisioned.v1": {
            "provisioningId": "33333333-3333-4333-8333-333333333333",
            "userId": "11111111-1111-4111-8111-111111111111",
            "workspaceId": "44444444-4444-4444-8444-444444444444",
            "ownerMembershipId": "55555555-5555-4555-8555-555555555555",
            "workspaceType": "PERSONAL",
            "provisionedAt": "2026-12-04T10:01:00Z",
        },
    }

    for event_type, payload in valid_payloads.items():
        validator = payload_validators[event_type]
        assert_valid(validator, payload, f"{event_type} positive fixture")
        assert_invalid(validator, {**payload, "unexpected": True}, f"{event_type} extra property")
        missing = dict(payload)
        missing.pop(next(iter(payload)))
        assert_invalid(validator, missing, f"{event_type} missing required property")
        schema = load_json(payload_paths[event_type])
        for field, definition in schema["properties"].items():
            if definition.get("format") in ("uuid", "date-time"):
                bad = {**payload, field: "not-a-valid-" + definition["format"]}
                assert_invalid(validator, bad, f"{event_type} invalid {field}")

    user_validator = payload_validators["UserEmailVerified.v1"]
    user_payload = valid_payloads["UserEmailVerified.v1"]
    for field, value in (("userId", "not-a-uuid"), ("verifiedAt", "not-a-date"),
                         ("countryCode", "IND"), ("baseCurrency", "US"),
                         ("workspaceDisplayName", "")):
        bad = {**user_payload, field: value}
        assert_invalid(user_validator, bad, f"UserEmailVerified invalid {field}")

    envelope = {
        "eventId": "66666666-6666-4666-8666-666666666666",
        "eventType": "UserEmailVerified.v1",
        "eventVersion": 1,
        "occurredAt": "2026-12-04T10:00:00Z",
        "producer": "identity-service",
        "correlationId": "77777777-7777-4777-8777-777777777777",
        "aggregateId": "11111111-1111-4111-8111-111111111111",
        "payload": user_payload,
    }
    assert_valid(envelope_validator, envelope, "event envelope positive fixture")
    assert_invalid(envelope_validator, {**envelope, "unknown": "no"}, "envelope extra property")
    assert_invalid(envelope_validator, {**envelope, "eventId": "bad"}, "envelope invalid UUID")
    assert_invalid(envelope_validator, {**envelope, "occurredAt": "bad"}, "envelope invalid date-time")
    assert_invalid(envelope_validator, {**envelope, "payload": []}, "envelope non-object payload")

    # JSON Schema cannot express equality between two sibling fields; enforce it
    # as an explicit contract invariant in the producer/consumer test suite.
    def assert_version_matches(instance: dict) -> None:
        match = re.search(r"\.v([1-9][0-9]*)$", instance["eventType"])
        assert match and int(match.group(1)) == instance["eventVersion"], (
            "eventType version suffix must equal eventVersion"
        )

    assert_version_matches(envelope)
    mismatched = {**envelope, "eventVersion": 2}
    assert_valid(envelope_validator, mismatched, "structurally valid envelope before semantic check")
    try:
        assert_version_matches(mismatched)
    except AssertionError:
        pass
    else:
        raise AssertionError("eventType/eventVersion mismatch unexpectedly passed")

    openapi_paths = [
        ROOT / "contracts" / "openapi" / "identity-wp04-setup.yaml",
        ROOT / "contracts" / "openapi" / "identity-v1.yaml",
        ROOT / "contracts" / "openapi" / "workspace-v1.yaml",
    ]
    for openapi_path in openapi_paths:
        openapi = yaml.safe_load(openapi_path.read_text(encoding="utf-8"))
        validate(openapi)
        assert isinstance(openapi.get("paths"), dict) and openapi["paths"], (
            f"{openapi_path.name}: OpenAPI paths must be a non-empty mapping"
        )
        # Validate every local JSON Pointer reference, including nested component refs.
        def walk_refs(node):
            if isinstance(node, dict):
                ref = node.get("$ref")
                if isinstance(ref, str) and ref.startswith("#/"):
                    target = openapi
                    for token in ref[2:].split("/"):
                        token = token.replace("~1", "/").replace("~0", "~")
                        assert isinstance(target, dict) and token in target, (
                            f"{openapi_path.name}: unresolved local reference {ref}"
                        )
                        target = target[token]
                for value in node.values():
                    walk_refs(value)
            elif isinstance(node, list):
                for value in node:
                    walk_refs(value)

        walk_refs(openapi)
        schemas = openapi.get("components", {}).get("schemas", {})
        assert isinstance(schemas, dict) and schemas, (
            f"{openapi_path.name}: components.schemas must be a non-empty mapping"
        )
        assert all(isinstance(schema, dict) for schema in schemas.values()), (
            f"{openapi_path.name}: every component schema must be an object"
        )
        if openapi_path.name in {"identity-v1.yaml", "workspace-v1.yaml"}:
            assert openapi.get("x-contract-status") == "product-owner-approved-pending-service-owner-review", (
                f"{openapi_path.name}: product-owner API approval status must be explicit"
            )
            problem_schema = schemas.get("ProblemDetails", {})
            assert {"type", "title", "status", "code", "traceId"}.issubset(
                set(problem_schema.get("required", []))
            ), f"{openapi_path.name}: RFC 9457 ProblemDetails contract is incomplete"
        if openapi_path.name == "identity-v1.yaml":
            for operation_path in ("/auth/register", "/auth/setup"):
                params = openapi["paths"][operation_path]["post"].get("parameters", [])
                assert any(p.get("$ref") == "#/components/parameters/IdempotencyKey" for p in params), (
                    f"identity-v1.yaml: {operation_path} must require Idempotency-Key"
                )
            assert "RefreshRequestNonce" in openapi["components"]["parameters"]
        if openapi_path.name == "workspace-v1.yaml":
            required_schemas = {"WorkspaceListResponse", "WorkspaceSummary", "WorkspaceDetails", "ProblemDetails"}
            assert required_schemas.issubset(schemas), (
                "workspace-v1.yaml: missing required component schemas "
                + ", ".join(sorted(required_schemas - set(schemas)))
            )
            detail = schemas["WorkspaceDetails"]
            required_detail_fields = {
                "workspaceId", "displayName", "workspaceType", "baseCurrency",
                "countryCode", "membershipRole", "status", "createdAt"
            }
            assert required_detail_fields.issubset(set(detail.get("required", []))), (
                "workspace-v1.yaml: WorkspaceDetails required fields are incomplete"
            )
            detail_properties = detail.get("properties", {})
            assert detail_properties.get("baseCurrency", {}).get("pattern") == "^[A-Z]{3}$", (
                "workspace-v1.yaml: WorkspaceDetails.baseCurrency must use ISO 4217 code pattern"
            )
            assert detail_properties.get("countryCode", {}).get("pattern") == "^[A-Z]{2}$", (
                "workspace-v1.yaml: WorkspaceDetails.countryCode must use ISO 3166-1 alpha-2 pattern"
            )
            assert detail_properties.get("workspaceType", {}).get("const") == "PERSONAL", (
                "workspace-v1.yaml: first-slice WorkspaceDetails.workspaceType must be PERSONAL"
            )
            assert "/workspaces" in openapi["paths"] and "get" in openapi["paths"]["/workspaces"], (
                "workspace-v1.yaml: list workspaces operation is required"
            )
            list_response = openapi["paths"]["/workspaces"]["get"]["responses"]["200"]
            list_ref = list_response["content"]["application/json"]["schema"].get("$ref")
            assert list_ref == "#/components/schemas/WorkspaceListResponse", (
                "workspace-v1.yaml: list endpoint must reference WorkspaceListResponse"
            )

    print("PASS: Draft 2020-12 schema meta-validation (4 schemas)")
    print("PASS: UUID/date-time format assertions and positive/negative payload fixtures")
    print("PASS: envelope structure and eventType/eventVersion semantic invariant")
    print(f"PASS: OpenAPI 3.1 validation ({len(openapi_paths)} contracts)")


if __name__ == "__main__":
    main()
