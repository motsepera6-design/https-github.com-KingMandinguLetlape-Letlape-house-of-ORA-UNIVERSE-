"""Secrets Manager — vault abstraction. No secrets in the repo, ever.

Backends:
- EnvSecretsBackend  : reads from environment (default, works everywhere)
- AzureKeyVaultBackend: stub-ready adapter (activates when azure-keyvault installed)
"""
from abc import ABC, abstractmethod
import os
from core.logging import get_logger

log = get_logger("groovcore.secrets")


class SecretsBackend(ABC):
    @abstractmethod
    def get(self, name: str) -> str | None: ...
    @abstractmethod
    def rotate(self, name: str, new_value: str) -> bool: ...


class EnvSecretsBackend(SecretsBackend):
    def get(self, name: str) -> str | None:
        return os.environ.get(name)

    def rotate(self, name: str, new_value: str) -> bool:
        # Env vars are immutable at runtime — rotation happens at deploy layer.
        log.info(f"rotation requested for {name}: defer to deploy platform")
        return False


class AzureKeyVaultBackend(SecretsBackend):
    """Azure Key Vault adapter — activates when SDK + GROOVCORE_AZURE_VAULT_URL present."""

    def __init__(self, vault_url: str):
        self.vault_url = vault_url
        self._client = None
        try:
            from azure.identity import DefaultAzureCredential  # type: ignore
            from azure.keyvault.secrets import SecretClient  # type: ignore
            self._client = SecretClient(vault_url=vault_url, credential=DefaultAzureCredential())
            log.info("azure key vault backend active")
        except ImportError:
            log.info("azure SDK not installed — key vault backend inert")

    def get(self, name: str) -> str | None:
        if not self._client:
            return None
        try:
            return self._client.get_secret(name).value
        except Exception as exc:  # noqa: BLE001
            log.error(f"vault get failed for {name}: {exc}")
            return None

    def rotate(self, name: str, new_value: str) -> bool:
        if not self._client:
            return False
        try:
            self._client.set_secret(name, new_value)
            log.info(f"rotated secret {name} in azure key vault")
            return True
        except Exception as exc:  # noqa: BLE001
            log.error(f"vault rotate failed for {name}: {exc}")
            return False


def get_secrets_backend() -> SecretsBackend:
    vault_url = os.environ.get("GROOVCORE_AZURE_VAULT_URL", "")
    if vault_url:
        backend = AzureKeyVaultBackend(vault_url)
        if backend._client is not None:
            return backend
    return EnvSecretsBackend()
