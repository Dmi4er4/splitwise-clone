"""
Application configuration using Pydantic Settings.
"""
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""
    
    # Database
    DATABASE_URL: str = 'sqlite+aiosqlite:///./splitwise_clone.db'
    
    # JWT
    SECRET_KEY: str = 'your-secret-key-change-in-production'
    ALGORITHM: str = 'HS256'
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    CORS_ORIGINS: List[str] = ['http://localhost:5173', 'http://localhost:3000']
    
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=True,
    )


settings = Settings()
