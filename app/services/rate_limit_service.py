"""
Rate Limiting Service for API request throttling
"""

import time
import logging
from typing import Dict, List
from collections import defaultdict

from app.models import RateLimitError

logger = logging.getLogger(__name__)


class RateLimitService:
    """Service for handling rate limiting"""
    
    def __init__(self, max_requests_per_minute: int = 60):
        self.max_requests_per_minute = max_requests_per_minute
        self.rate_limit_storage: Dict[str, List[float]] = defaultdict(list)
    
    def check_rate_limit(self, client_ip: str) -> bool:
        """Check if client has exceeded rate limit"""
        current_time = time.time()
        minute_ago = current_time - 60
        
        # Clean up old requests
        self.rate_limit_storage[client_ip] = [
            req_time for req_time in self.rate_limit_storage[client_ip]
            if req_time > minute_ago
        ]
        
        # Check if limit exceeded
        if len(self.rate_limit_storage[client_ip]) >= self.max_requests_per_minute:
            raise RateLimitError(
                f"Rate limit exceeded. Maximum {self.max_requests_per_minute} requests per minute."
            )
        
        # Record this request
        self.rate_limit_storage[client_ip].append(current_time)
        return True
    
    def get_remaining_requests(self, client_ip: str) -> int:
        """Get number of remaining requests for client"""
        current_time = time.time()
        minute_ago = current_time - 60
        
        # Clean up old requests
        self.rate_limit_storage[client_ip] = [
            req_time for req_time in self.rate_limit_storage[client_ip]
            if req_time > minute_ago
        ]
        
        return max(0, self.max_requests_per_minute - len(self.rate_limit_storage[client_ip]))
    
    def reset_rate_limit(self, client_ip: str) -> None:
        """Reset rate limit for specific client"""
        self.rate_limit_storage[client_ip] = []
        logger.info(f"Rate limit reset for client: {client_ip}")
