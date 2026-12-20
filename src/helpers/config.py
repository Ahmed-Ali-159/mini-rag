from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # .../mini-rag/src

class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str

    FILE_ALLOWED_TYPES: list[str]   # Allowed file types for upload
    FILE_MAX_SIZE_MB: int           # Maximum file size in MB for upload
    FILE_DEFAULT_CHUNK_SIZE: int    # Default chunk size in bytes for file processing
    
    MONGODB_URL: str                # MongoDB connection URL
    MONGODB_DATABASE: str           # MongoDB database name


    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",  # Path to the .env file
        env_file_encoding="utf-8",  # Encoding of the .env file
    )

def get_settings() -> Settings:
    return Settings()


        