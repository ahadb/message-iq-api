"""
Configuration Service for environment and settings management
"""

import os
import logging
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # API Configuration
    app_name: str = "Email-Slack Automation API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    openai_model: str = "gpt-4o-mini"
    openai_temperature: float = 0.0
    
    # Supabase Configuration
    supabase_url: Optional[str] = Field(None, env="SUPABASE_URL")
    supabase_anon_key: Optional[str] = Field(None, env="SUPABASE_ANON_KEY")
    
    # Rate Limiting Configuration
    max_requests_per_minute: int = 60
    max_message_count: int = 100
    max_text_length: int = 10000
    
    # Logging Configuration
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class ConfigService:
    """Service for managing application configuration"""
    
    def __init__(self):
        self.settings = Settings()
        self._validate_required_settings()
    
    def _validate_required_settings(self) -> None:
        """Validate that required settings are present"""
        if not self.settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required")
        
        logger.info("✅ Configuration validated successfully")
    
    def get_openai_config(self) -> dict:
        """Get OpenAI configuration"""
        return {
            "api_key": self.settings.openai_api_key,
            "model": self.settings.openai_model,
            "temperature": self.settings.openai_temperature
        }
    
    def get_supabase_config(self) -> dict:
        """Get Supabase configuration"""
        return {
            "url": self.settings.supabase_url,
            "key": self.settings.supabase_anon_key
        }
    
    def is_supabase_configured(self) -> bool:
        """Check if Supabase is configured"""
        return bool(self.settings.supabase_url and self.settings.supabase_anon_key)
    
    def get_rate_limit_config(self) -> dict:
        """Get rate limiting configuration"""
        return {
            "max_requests_per_minute": self.settings.max_requests_per_minute,
            "max_message_count": self.settings.max_message_count,
            "max_text_length": self.settings.max_text_length
        }
    
    def get_app_config(self) -> dict:
        """Get application configuration"""
        return {
            "name": self.settings.app_name,
            "version": self.settings.app_version,
            "debug": self.settings.debug
        }
