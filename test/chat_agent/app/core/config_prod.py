
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
import logging,os
from urllib.parse import quote_plus

logger = logging.getLogger("app_logger")


class ProdSettings(BaseSettings):
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",
    )
    
    # Basic app settings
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
        """
        MySQL connection URI for SQLAlchemy (mysql+mysqlconnector).
        Password is URL-encoded to be safe for special characters.
        """
        encoded_password = quote_plus(self.DB_PASSWORD)
        uri = f"mysql+mysqldb://{self.DB_USER}:{encoded_password}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        # Do not log full URI in prod; show masked version for debugging only
        try:
            masked = uri.replace(encoded_password, "****")
            logger.debug("Database URI (masked): %s", masked)
        except Exception:
            logger.debug("Database URI created")
        return uri

    @field_validator("ACCESS_TOKEN_EXPIRE_HOURS", mode="before")
    @classmethod
    def _ensure_int_expiry(cls, v):
        try:
            return int(v)
        except Exception:
            raise ValueError("ACCESS_TOKEN_EXPIRE_HOURS must be an integer")


# Create singleton settings instance and log failures without leaking secrets
try:
    settings = ProdSettings()
    logger.info("Production settings loaded")
except Exception as e:
    logger.exception("Failed to load production settings: %s", str(e))
    # Re-raise so app fails fast in prod if required vars are missing
    raise