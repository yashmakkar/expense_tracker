from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    sqlite_database_path: str = "expense_tracker.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def database_path(self) -> Path:
        return Path(self.sqlite_database_path).expanduser()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
