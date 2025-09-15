"""
Dependency injection container for the API
"""

from app.services import LLMService, DatabaseService, ConfigService, RateLimitService

# Global service instances
config_service = ConfigService()
llm_service = LLMService()
database_service = DatabaseService()
rate_limit_service = RateLimitService()


def get_config_service() -> ConfigService:
    """Get config service instance"""
    return config_service


def get_llm_service() -> LLMService:
    """Get LLM service instance"""
    return llm_service


def get_database_service() -> DatabaseService:
    """Get database service instance"""
    return database_service


def get_rate_limit_service() -> RateLimitService:
    """Get rate limit service instance"""
    return rate_limit_service
