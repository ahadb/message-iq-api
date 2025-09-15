"""
Custom exceptions for the Email-Slack Automation API
"""


class APIException(Exception):
    """Base exception for API errors"""
    def __init__(self, message: str, error_code: str = "API_ERROR", status_code: int = 500):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(self.message)


class ValidationError(APIException):
    """Raised when input validation fails"""
    def __init__(self, message: str, field: str = None):
        super().__init__(message, "VALIDATION_ERROR", 400)
        self.field = field


class LLMError(APIException):
    """Raised when LLM processing fails"""
    def __init__(self, message: str):
        super().__init__(message, "LLM_ERROR", 502)


class DatabaseError(APIException):
    """Raised when database operations fail"""
    def __init__(self, message: str):
        super().__init__(message, "DATABASE_ERROR", 503)


class RateLimitError(APIException):
    """Raised when rate limit is exceeded"""
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, "RATE_LIMIT_ERROR", 429)
