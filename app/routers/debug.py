"""
Debug router for debugging and diagnostic endpoints
"""

import time
import logging
from fastapi import APIRouter, Depends

from app.models import DebugEnvironment, DebugConfig, DebugResponse, RootResponse
from app.services import ConfigService
from app.dependencies import get_config_service

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(tags=["debug"])


@router.get("/debug/env", 
            summary="Environment debug endpoint",
            description="Check environment variable configuration (for debugging)")
async def debug_env(config_service: ConfigService = Depends(get_config_service)):
    """Debug environment variables"""
    rate_limit_config = config_service.get_rate_limit_config()
    supabase_config = config_service.get_supabase_config()
    
    return DebugResponse(
        environment=DebugEnvironment(
            OPENAI_API_KEY="set" if config_service.settings.openai_api_key else "missing",
            SUPABASE_URL="set" if supabase_config["url"] else "missing",
            SUPABASE_ANON_KEY="set" if supabase_config["key"] else "missing"
        ),
        config=DebugConfig(
            max_requests_per_minute=rate_limit_config["max_requests_per_minute"],
            max_message_count=rate_limit_config["max_message_count"],
            max_text_length=rate_limit_config["max_text_length"]
        )
    )


@router.get("/", 
            summary="Root endpoint",
            description="Basic API status check")
async def root(config_service: ConfigService = Depends(get_config_service)):
    """Root endpoint - basic status check"""
    app_config = config_service.get_app_config()
    
    return RootResponse(
        status="alive",
        service=app_config["name"],
        version=app_config["version"],
        timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ")
    )
