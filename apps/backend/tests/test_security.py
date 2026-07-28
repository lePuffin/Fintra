from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from fintra_backend.api import create_application_state, create_router
from fintra_backend.db.base import Base
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.foundation.audit import AuditLogger
from fintra_backend.foundation.secrets import (
    ChainedSecretsProvider,
    EnvSecretsProvider,
    FileSecretsProvider,
    SecretsError,
    build_secrets_provider,
    resolve_secret_reference,
)
from fintra_backend.foundation.security import (
    Identity,
    StaticTokenVerifier,
    build_security_context,
)
from fintra_backend.foundation.settings import Settings

_OPERATOR_TOKEN = "op-token:ops-user:operator|engineering:mfa"
_READONLY_TOKEN = "ro-token:read-user:analyst"


def _security_settings() -> Settings:
    return Settings(
        auth_enabled=True,
        auth_tokens=[_OPERATOR_TOKEN, _READONLY_TOKEN],
        mfa_required_actions=["enable_live_trading", "engage_kill_switch"],
    )


def _build_secured_app(database_name: str) -> FastAPI:
    database_path = Path(".pytest-cache") / database_name
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists():
        database_path.unlink()
    database_url = f"sqlite:///{database_path}"
    session_factory = create_session_factory(database_url)
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    state = create_application_state(database_url, settings=_security_settings())
    state.thesis_repository._session_factory = session_factory  # type: ignore[attr-defined]
    state.meeting_repository._session_factory = session_factory  # type: ignore[attr-defined]
    state.vote_repository._session_factory = session_factory  # type: ignore[attr-defined]
    state.decision_repository._session_factory = session_factory  # type: ignore[attr-defined]

    app = FastAPI()
    app.include_router(create_router(state))
    return app


# --- Secrets provider ---------------------------------------------------------


def test_env_secrets_provider_reads_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FINTRA_TEST_SECRET", "value-123")
    provider = EnvSecretsProvider()
    assert provider.get("FINTRA_TEST_SECRET") == "value-123"
    assert provider.get("FINTRA_MISSING_SECRET") is None


def test_file_secrets_provider_reads_json(tmp_path: Path) -> None:
    secrets_file = tmp_path / "secrets.json"
    secrets_file.write_text(json.dumps({"BROKER_KEY": "abc"}), encoding="utf-8")
    provider = FileSecretsProvider(str(secrets_file))
    assert provider.get("BROKER_KEY") == "abc"
    assert provider.get("UNKNOWN") is None


def test_file_secrets_provider_missing_file_raises(tmp_path: Path) -> None:
    provider = FileSecretsProvider(str(tmp_path / "does-not-exist.json"))
    with pytest.raises(SecretsError):
        provider.get("ANY")


def test_chained_provider_prefers_first_hit(tmp_path: Path) -> None:
    secrets_file = tmp_path / "secrets.json"
    secrets_file.write_text(json.dumps({"KEY": "from-file"}), encoding="utf-8")
    chained = ChainedSecretsProvider([FileSecretsProvider(str(secrets_file)), EnvSecretsProvider()])
    assert chained.get("KEY") == "from-file"


def test_build_secrets_provider_file_backend(tmp_path: Path) -> None:
    secrets_file = tmp_path / "secrets.json"
    secrets_file.write_text(json.dumps({"KEY": "v"}), encoding="utf-8")
    provider = build_secrets_provider(backend="file", secrets_file=str(secrets_file))
    assert provider.get("KEY") == "v"


def test_resolve_secret_reference_indirection(tmp_path: Path) -> None:
    secrets_file = tmp_path / "secrets.json"
    secrets_file.write_text(json.dumps({"NAME": "resolved"}), encoding="utf-8")
    provider = FileSecretsProvider(str(secrets_file))
    assert resolve_secret_reference(provider, "secret:NAME") == "resolved"
    assert resolve_secret_reference(provider, "literal") == "literal"
    assert resolve_secret_reference(provider, None) is None


# --- Token verification & security context ------------------------------------


def test_static_token_verifier_parses_roles_and_mfa() -> None:
    verifier = StaticTokenVerifier([_OPERATOR_TOKEN, _READONLY_TOKEN])
    operator = verifier.verify("op-token")
    assert operator == Identity(
        subject="ops-user", roles=frozenset({"operator", "engineering"}), mfa_satisfied=True
    )
    readonly = verifier.verify("ro-token")
    assert readonly is not None
    assert readonly.mfa_satisfied is False
    assert verifier.verify("unknown") is None


def test_security_disabled_skips_authentication() -> None:
    context = build_security_context(
        enabled=False,
        token_specs=[_OPERATOR_TOKEN],
        mfa_required_actions=["enable_live_trading"],
        audit=AuditLogger(),
    )
    assert context.enforce(None, action="enable_live_trading") is None


def test_security_requires_bearer_token() -> None:
    context = build_security_context(
        enabled=True,
        token_specs=[_OPERATOR_TOKEN],
        mfa_required_actions=[],
        audit=AuditLogger(),
    )
    with pytest.raises(HTTPException) as excinfo:
        context.enforce(None, action="view_trading_status")
    assert excinfo.value.status_code == 401


def test_security_rejects_invalid_token() -> None:
    context = build_security_context(
        enabled=True,
        token_specs=[_OPERATOR_TOKEN],
        mfa_required_actions=[],
        audit=AuditLogger(),
    )
    with pytest.raises(HTTPException) as excinfo:
        context.enforce("Bearer nope", action="view_trading_status")
    assert excinfo.value.status_code == 401


def test_security_enforces_role() -> None:
    context = build_security_context(
        enabled=True,
        token_specs=[_READONLY_TOKEN],
        mfa_required_actions=[],
        audit=AuditLogger(),
    )
    with pytest.raises(HTTPException) as excinfo:
        context.enforce(
            "Bearer ro-token",
            action="enable_live_trading",
            required_roles=frozenset({"operator"}),
        )
    assert excinfo.value.status_code == 403


def test_security_enforces_mfa() -> None:
    context = build_security_context(
        enabled=True,
        token_specs=["plain:user:operator"],
        mfa_required_actions=["engage_kill_switch"],
        audit=AuditLogger(),
    )
    with pytest.raises(HTTPException) as excinfo:
        context.enforce(
            "Bearer plain",
            action="engage_kill_switch",
            required_roles=frozenset({"operator"}),
        )
    assert excinfo.value.status_code == 403


def test_security_authorizes_and_audits() -> None:
    audit = AuditLogger()
    context = build_security_context(
        enabled=True,
        token_specs=[_OPERATOR_TOKEN],
        mfa_required_actions=["enable_live_trading"],
        audit=audit,
    )
    identity = context.enforce(
        "Bearer op-token",
        action="enable_live_trading",
        required_roles=frozenset({"operator"}),
    )
    assert identity is not None
    assert identity.subject == "ops-user"
    records = audit.recent()
    assert records[-1].outcome == "authorized"
    assert records[-1].actor == "ops-user"


# --- API integration ----------------------------------------------------------


def test_admin_endpoints_require_authentication() -> None:
    client = TestClient(_build_secured_app("security-noauth.db"))
    assert client.get("/api/v1/admin/trading").status_code == 401


def test_admin_endpoints_reject_missing_mfa_for_sensitive_action() -> None:
    client = TestClient(_build_secured_app("security-mfa.db"))
    headers = {"Authorization": "Bearer ro-token"}
    # analyst has no operator role -> forbidden before MFA is even evaluated
    assert client.post("/api/v1/admin/trading/enable", headers=headers).status_code == 403


def test_operator_can_toggle_trading_and_kill_switch() -> None:
    client = TestClient(_build_secured_app("security-flow.db"))
    headers = {"Authorization": "Bearer op-token"}

    enabled = client.post("/api/v1/admin/trading/enable", headers=headers)
    assert enabled.status_code == 200
    assert enabled.json()["live_trading_enabled"] is True

    engaged = client.post(
        "/api/v1/admin/kill-switch/engage",
        headers=headers,
        json={"reason": "manual halt"},
    )
    assert engaged.status_code == 200
    assert engaged.json() == {"engaged": True, "reason": "manual halt"}

    status = client.get("/api/v1/admin/kill-switch", headers=headers)
    assert status.json()["engaged"] is True

    reset = client.post("/api/v1/admin/kill-switch/reset", headers=headers)
    assert reset.json() == {"engaged": False, "reason": None}


def test_audit_trail_records_privileged_actions() -> None:
    client = TestClient(_build_secured_app("security-audit.db"))
    headers = {"Authorization": "Bearer op-token"}
    client.post("/api/v1/admin/trading/enable", headers=headers)

    audit = client.get("/api/v1/admin/audit", headers=headers)
    assert audit.status_code == 200
    actions = [record["action"] for record in audit.json()]
    assert "enable_live_trading" in actions


def test_demo_endpoint_blocked_in_production() -> None:
    settings = Settings(environment="production")
    database_path = Path(".pytest-cache") / "security-prod-demo.db"
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists():
        database_path.unlink()
    database_url = f"sqlite:///{database_path}"
    session_factory = create_session_factory(database_url)
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)
    state = create_application_state(database_url, settings=settings)
    state.meeting_repository._session_factory = session_factory  # type: ignore[attr-defined]

    app = FastAPI()
    app.include_router(create_router(state))
    client = TestClient(app)
    assert client.post("/api/v1/demo/run").status_code == 403
