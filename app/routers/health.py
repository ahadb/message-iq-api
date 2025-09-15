"""
Health router for health check endpoints
"""

import time
import logging
from fastapi import APIRouter, Depends

from app.models import HealthServices, HealthResponse
from app.services import LLMService, DatabaseService
from app.dependencies import get_llm_service, get_database_service

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(tags=["health"])


@router.get("/health", 
            summary="Health check endpoint",
            description="Check the health status of the API and its dependencies")
async def health(
    llm_service: LLMService = Depends(get_llm_service),
    database_service: DatabaseService = Depends(get_database_service)
):
    """Health check endpoint"""
    services = HealthServices(
        api=True,
        llm=llm_service.is_initialized(),
        database=database_service.test_connection()
    )
    
    # Check database error if available but not working
    database_error = None
    if database_service.is_available() and not services.database:
        database_error = "Database connection test failed"
    
    # Determine overall status
    status = "healthy"
    error = None
    if not services.llm:
        status = "unhealthy"
        error = "LLM service not available"
    
    return HealthResponse(
        status=status,
        timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        services=services,
        error=error,
        database_error=database_error
    )
