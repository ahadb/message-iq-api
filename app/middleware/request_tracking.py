"""
Request tracking middleware for logging and request ID management
"""

import uuid
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class RequestTrackingMiddleware(BaseHTTPMiddleware):
    """Middleware for tracking requests with unique IDs and logging"""
    
    async def dispatch(self, request: Request, call_next):
        """Process request and add tracking information"""
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Log request start
        logger.info(f"Request started: {request_id} - {request.method} {request.url}")
        
        # Process request
        response = await call_next(request)
        
        # Log request completion
        logger.info(f"Request completed: {request_id} - Status: {response.status_code}")
        
        return response
