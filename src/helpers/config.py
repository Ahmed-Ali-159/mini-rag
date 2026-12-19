from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str

    FILE_ALLOWED_TYPES: list[str]  # Allowed file types for upload
    FILE_MAX_SIZE_MB: int  # Maximum file size in MB for upload
    FILE_DEFAULT_CHUNK_SIZE: int  # Default chunk size in bytes for file processing

    class Config:
        env_file = ".env"

def get_settings() -> Settings:
    return Settings()


        