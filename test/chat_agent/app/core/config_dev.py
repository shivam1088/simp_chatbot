
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from dotenv import load_dotenv
import logging
from urllib.parse import quote_plus

# Load environment variables from .env file
load_dotenv(override=True) 

# Set up logger for this module
logger = logging.getLogger("app_logger")

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        validate_assignment=True
    )
    
 # Basic configurations
    GOOGLE_API_KEY: str = Field(default="", description="Google API Key")
    GOOGLE_MODEL_NAME: str = Field(default="", description="Google Model Name")
    GOOGLE_EMBEDDING_MODEL_NAME: str = Field(default="", description="Google Embedding Model Name")
    QDRANT_URL: str = Field(default="", description="QDRANT URL")
    QDRANT_COLLECTION: str = Field(default="", description="QDRANT Collection Name")
    CHAT_LOG: str = Field(default="log/", description="Chat log file path")
    # FILE_HANDLING_API_KEY: str = Field(default="", description="File handling API endpoint")
    GOOGLE_EMBEDDING_DIMENSION: int = Field(default=768, description="Dimension of Google embeddings")


    @property
    def DB_URI(self) -> str:
        """Generate MySQL connection URI with encoded password."""
        encoded_password = quote_plus(self.DB_PASSWORD)
        uri = f"mysql+mysqldb://{self.DB_USER}:{encoded_password}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        logger.debug(f"Database URI (password masked): {uri.replace(encoded_password, '****')}")
        return uri

# Create a global settings object
settings = Settings()