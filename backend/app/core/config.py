from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "DrishtiKosh Backend"

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/drishtikosh_db"

    # Security
    SECRET_KEY: str = "CHANGE_THIS_LATER"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Google Cloud / Vertex AI
    GOOGLE_APPLICATION_CREDENTIALS: str | None = None
    PROJECT_ID: str = "drishtikosh-genai"
    LOCATION: str = "us-central1"
    GEMINI_API_KEY: str | None = None

    class Config:
        env_file = ".env"

settings = Settings()
