from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # .../mini-rag/src

class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str

    FILE_ALLOWED_TYPES: list[str]   # Allowed file types for upload
    FILE_MAX_SIZE_MB: int           # Maximum file size in MB for upload
    FILE_DEFAULT_CHUNK_SIZE: int    # Default chunk size in bytes for file processing
    
    # MONGODB_URL: str                # MongoDB connection URL
    # MONGODB_DATABASE: str           # MongoDB database name

    POSTGRES_USERNAME: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_MAIN_DATABASE: str

    GENERATION_BACKEND: str
    EMBEDDING_BACKEND: str

    OPENAI_API_KEY: str = None
    OPENAI_API_URL: str = None 
    COHERE_API_KEY: str = None

    GENERATION_MODEL_ID: str = None
    EMBEDDING_MODEL_ID: str = None
    EMBEDDING_MODEL_SIZE: int = None

    INPUT_DEFAULT_MAX_CHARACTERS: int = None
    GENERATION_DEFAULT_MAX_TOKENS: int = None
    GENERATION_DEFAULT_TEMPERATURE: float = None

    VECTOR_DB_BACKEND: str
    VECTOR_DB_PATH: str
    VECTOR_DB_DISTANCE_METHOD: str = None

    PRIMARY_LANG: str = "en"
    DEFAULT_LANG: str = "en"


    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",  # Path to the .env file
        env_file_encoding="utf-8",  # Encoding of the .env file
    )

def get_settings() -> Settings:
    return Settings()


        