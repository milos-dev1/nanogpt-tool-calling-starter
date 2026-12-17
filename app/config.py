"""Environment-based settings for the learning project."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    nanogpt_api_key: str = ""
    nanogpt_base_url: str = "https://api.nano-gpt.com/api/v1"
    nanogpt_model: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
