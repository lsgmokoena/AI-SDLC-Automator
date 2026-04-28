"""
Configuration Management
-----------------------
Centralized configuration using Pydantic settings.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Service Configuration
    service_name: str = "ai-analysis-service"
    service_port: int = 8001
    log_level: str = "INFO"
    
    # AI Configuration
    ai_model: str = "mock"  # Options: mock, openai, azure, local
    ai_temperature: float = 0.7
    ai_max_tokens: int = 500
    
    # OpenAI Configuration
    openai_api_key: str | None = None
    openai_model: str = "gpt-4"
    
    # Azure OpenAI Configuration
    azure_openai_endpoint: str | None = None
    azure_openai_key: str | None = None
    azure_openai_deployment: str | None = None
    
    # Integration
    incident_service_url: str = "http://127.0.0.1:8000"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
