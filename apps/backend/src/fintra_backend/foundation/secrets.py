"""Secrets resolution layer.

Provides a provider abstraction so runtime secrets can be sourced from the
environment locally and from an external secrets manager in production without
changing call sites. The file-backed provider is intentionally shaped like a
remote secrets manager (namespaced key lookup) so it can be swapped for a real
Vault / cloud secrets client by replacing a single provider implementation.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Protocol, runtime_checkable


class SecretsError(RuntimeError):
    """Raised when a secrets source cannot be read."""


@runtime_checkable
class SecretsProvider(Protocol):
    def get(self, name: str) -> str | None: ...


class EnvSecretsProvider:
    """Reads secrets from process environment variables."""

    def get(self, name: str) -> str | None:
        value = os.getenv(name)
        return value if value else None


class FileSecretsProvider:
    """Reads secrets from a JSON file mapping name -> value.

    Shaped like an external secrets manager: values are looked up by name and
    the backing store is loaded once and cached. Swap this class for a real
    Vault/cloud client to move to managed secrets without touching call sites.
    """

    def __init__(self, path: str) -> None:
        self._path = Path(path)
        self._cache: dict[str, str] | None = None

    def _load(self) -> dict[str, str]:
        if self._cache is None:
            try:
                raw = json.loads(self._path.read_text(encoding="utf-8"))
            except FileNotFoundError as error:
                raise SecretsError(f"Secrets file not found: {self._path}") from error
            except json.JSONDecodeError as error:
                raise SecretsError(f"Secrets file is not valid JSON: {self._path}") from error
            if not isinstance(raw, dict):
                raise SecretsError("Secrets file must contain a JSON object")
            self._cache = {str(key): str(value) for key, value in raw.items()}
        return self._cache

    def get(self, name: str) -> str | None:
        return self._load().get(name)


class ChainedSecretsProvider:
    """Resolves a secret from the first provider that returns a value."""

    def __init__(self, providers: list[SecretsProvider]) -> None:
        self._providers = providers

    def get(self, name: str) -> str | None:
        for provider in self._providers:
            value = provider.get(name)
            if value is not None:
                return value
        return None


_SECRET_PREFIX = "secret:"


def build_secrets_provider(
    *, backend: str, secrets_file: str | None = None
) -> SecretsProvider:
    """Build a secrets provider from configuration.

    ``env`` (default) reads from environment variables. ``file`` reads from a
    JSON secrets file and falls back to the environment, mirroring how a managed
    secrets manager would be layered over environment defaults.
    """

    if backend.lower() == "file" and secrets_file:
        return ChainedSecretsProvider([FileSecretsProvider(secrets_file), EnvSecretsProvider()])
    return EnvSecretsProvider()


def resolve_secret_reference(provider: SecretsProvider, value: str | None) -> str | None:
    """Resolve indirect secret references of the form ``secret:NAME``.

    Plain values pass through unchanged so configuration can mix literal values
    (local dev) with managed references (production).
    """

    if value is None:
        return None
    if value.startswith(_SECRET_PREFIX):
        return provider.get(value[len(_SECRET_PREFIX) :])
    return value
