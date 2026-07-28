"""HTTP authentication, authorization, and step-up (MFA) gating.

This is an OIDC-shaped abstraction: a :class:`TokenVerifier` turns a bearer
token into an :class:`Identity`. Locally a static, config-driven verifier is
used so the platform is fully testable without an external identity provider;
in production the verifier is replaced with a real OIDC/JWT verifier without
changing any call site.

Sensitive actions (enabling live trading, engaging the kill switch) require the
caller's identity to carry a satisfied multi-factor claim. Every privileged
authorization decision is written to the audit log.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from fastapi import HTTPException, status

from fintra_backend.foundation.audit import AuditLogger


@dataclass(slots=True, frozen=True)
class Identity:
    subject: str
    roles: frozenset[str]
    mfa_satisfied: bool = False

    def has_role(self, role: str) -> bool:
        return role in self.roles


@runtime_checkable
class TokenVerifier(Protocol):
    def verify(self, token: str) -> Identity | None: ...


class StaticTokenVerifier:
    """Config-driven bearer-token verifier for local/test environments.

    Token specifications use the format::

        token:subject:role1|role2:mfa

    The trailing ``mfa`` segment is optional and, when present, marks the token
    as having satisfied a step-up challenge. Swap this class for an OIDC/JWT
    verifier in production; the resulting :class:`Identity` contract is identical.
    """

    def __init__(self, token_specs: list[str]) -> None:
        self._tokens: dict[str, Identity] = {}
        for spec in token_specs:
            identity = _parse_token_spec(spec)
            if identity is not None:
                token = spec.split(":", 1)[0].strip()
                self._tokens[token] = identity

    def verify(self, token: str) -> Identity | None:
        return self._tokens.get(token)


def _parse_token_spec(spec: str) -> Identity | None:
    parts = spec.split(":")
    if len(parts) < 3 or not parts[0].strip() or not parts[1].strip():
        return None
    subject = parts[1].strip()
    roles = frozenset(role.strip() for role in parts[2].split("|") if role.strip())
    mfa = any(segment.strip().lower() == "mfa" for segment in parts[3:])
    return Identity(subject=subject, roles=roles, mfa_satisfied=mfa)


@dataclass(slots=True)
class SecurityContext:
    """Runtime security policy and services shared across the API layer."""

    enabled: bool
    verifier: TokenVerifier
    audit: AuditLogger
    mfa_required_actions: frozenset[str] = field(default_factory=frozenset)

    def authenticate(self, authorization: str | None) -> Identity | None:
        """Resolve the caller identity from an ``Authorization`` header.

        When authentication is disabled (local/dev), returns ``None`` and
        downstream authorization checks are skipped.
        """

        if not self.enabled:
            return None
        if not authorization or not authorization.lower().startswith("bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing bearer token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token = authorization[len("bearer ") :].strip()
        identity = self.verifier.verify(token)
        if identity is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return identity

    def authorize(self, identity: Identity | None, *, required_roles: frozenset[str]) -> None:
        if not self.enabled or not required_roles:
            return
        assert identity is not None  # guaranteed by authenticate when enabled
        if identity.roles.isdisjoint(required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient role for this operation",
            )

    def require_mfa(self, identity: Identity | None, *, action: str) -> None:
        if not self.enabled:
            return
        if action not in self.mfa_required_actions:
            return
        assert identity is not None
        if not identity.mfa_satisfied:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Step-up authentication (MFA) required for this operation",
            )

    def enforce(
        self,
        authorization: str | None,
        *,
        action: str,
        required_roles: frozenset[str] = frozenset(),
    ) -> Identity | None:
        """Full privileged-access check: authn + authz + MFA + audit."""

        try:
            identity = self.authenticate(authorization)
            self.authorize(identity, required_roles=required_roles)
            self.require_mfa(identity, action=action)
        except HTTPException as error:
            self.audit.record(
                actor=_actor_label(authorization, self.enabled),
                action=action,
                outcome="denied",
                detail=str(error.detail),
            )
            raise
        self.audit.record(
            actor=identity.subject if identity else "anonymous",
            action=action,
            outcome="authorized",
        )
        return identity


def _actor_label(authorization: str | None, enabled: bool) -> str:
    if not enabled:
        return "anonymous"
    return "unauthenticated"


def build_security_context(
    *,
    enabled: bool,
    token_specs: list[str],
    mfa_required_actions: list[str],
    audit: AuditLogger,
    verifier: TokenVerifier | None = None,
) -> SecurityContext:
    resolved_verifier = verifier if verifier is not None else StaticTokenVerifier(token_specs)
    return SecurityContext(
        enabled=enabled,
        verifier=resolved_verifier,
        audit=audit,
        mfa_required_actions=frozenset(mfa_required_actions),
    )
