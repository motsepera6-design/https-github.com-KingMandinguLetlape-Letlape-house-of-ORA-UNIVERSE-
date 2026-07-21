"""Groovcore configuration — env-driven, no hardcoded secrets."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GROOVCORE_", env_file=".env", extra="ignore")

    env: str = "development"
    port: int = 8000
    jwt_secret: str = "dev-only-insecure-secret"
    jwt_issuer: str = "groovcore"
    token_ttl_minutes: int = 60
    sovereign_user: str = "papa-kgosi"
    sovereign_password: str = "change-me"
    redis_url: str = ""
    api_keys: str = ""
    cf_account_id: str = ""
    cf_api_token: str = ""
    database_url: str = ""           # Supabase (prod) / Neon (staging) Postgres DSN

    @property
    def api_key_set(self) -> set[str]:
        return {k.strip() for k in self.api_keys.split(",") if k.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
