"""
Centralized application configuration.

All values are read from environment variables (see backend/.env.example).
Nothing here should ever hold a real secret — local defaults are for
docker-compose / local-dev convenience only.
"""
from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- App ---
    APP_NAME: str = "CommuteAI API"
    ENV: str = "development"          # development | staging | production
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # --- Security ---
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # --- Database ---
    DATABASE_URL: str = "postgresql+psycopg2://commuteai:commuteai_dev_pw@localhost:5432/commuteai"

    # --- CORS ---
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:3001"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    # --- Google Maps ---
    GOOGLE_MAPS_API_KEY: str = ""   # empty -> google_maps_service falls back to a physics-based mock

    # --- OpenAI / RAG ---
    OPENAI_API_KEY: str = ""
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_LLM_MODEL: str = "gpt-3.5-turbo"
    VECTOR_STORE_URL: str = ""
    VECTOR_STORE_API_KEY: str = ""

    # --- ML model ---
    MODEL_PATH: str = "../ml-pipeline/models/xgboost_duration_model.joblib"
    MODEL_METADATA_PATH: str = "../ml-pipeline/models/model_metadata.json"

    # --- Background jobs ---
    TRAFFIC_COLLECTION_INTERVAL_MINUTES: int = 15
    ENABLE_BACKGROUND_JOBS: bool = True

    @field_validator("ENV")
    @classmethod
    def _validate_env(cls, v: str) -> str:
        allowed = {"development", "staging", "production"}
        if v not in allowed:
            raise ValueError(f"ENV must be one of {allowed}")
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
