from pydantic_settings import BaseSettings, SettingsConfigDict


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


settings = Settings()
