from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_name: str = "VerifyAI API"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/verifyai"
    jwt_secret: str = "development-only-change-this-secret-before-deploying"
    jwt_expire_minutes: int = 60
    cors_origins: str = "http://localhost:3000"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_embedding_model: str = "gemini-embedding-001"
    embedding_dimensions: int = 768
    bootstrap_reviewer_email: str = ""
    max_upload_mb: int = 10
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
