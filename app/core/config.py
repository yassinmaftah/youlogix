from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal
from pydantic import Field, SecretStr


class Settings(BaseSettings):
    APP_NAME: str = "YouLogiX"
    DATABASE_URL: str

    LLM_API_URL: str
    LLM_MODEL: str
    LLM_API_KEY: str = ""
    LLM_TIMEOUT: float = 60.0
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )
    JWT_SECRET_KEY: SecretStr = Field(min_length=32)
    JWT_ALGORITHM: Literal["HS256"] = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        gt=0,
        le=60,
    )


settings = Settings()
