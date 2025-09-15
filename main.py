from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
import uuid, sys, time, logging
from typing import List, Optional, Union

from dotenv import load_dotenv

# Import our modular models
from app.models import (
    APIException,
    ValidationError,
    LLMError,
    DatabaseError,
    RateLimitError,
    Message,
    SummarizeRequest,
    ErrorDetail,
    ErrorResponse,
    SummarizeData,
    SummarizeMeta,
    SummarizeResponse,
    HealthServices,
    HealthResponse,
    DebugEnvironment,
    DebugConfig,
    DebugResponse,
    RootResponse,
    MAX_MESSAGE_COUNT,
    MAX_TEXT_LENGTH
)

# Import our dependencies and routers
from app.dependencies import (
    config_service,
    llm_service,
    database_service,
    rate_limit_service
)
from app.routers import (
    summarize_router,
    health_router,
    debug_router
)
from app.middleware import (
    RequestTrackingMiddleware,
    add_cors_middleware,
    SecurityHeadersMiddleware
)

load_dotenv()

# --- Logging Setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("app.log")
    ]
)
logger = logging.getLogger(__name__)

# --- Setup ---
app = FastAPI(
    title="Email-Slack Automation API",
    description="AI-powered message summarization service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add middleware
app.add_middleware(RequestTrackingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
add_cors_middleware(app)

# Include routers
app.include_router(summarize_router)
app.include_router(health_router)
app.include_router(debug_router)

# --- Global Exception Handlers ---
@app.exception_handler(APIException)
async def api_exception_handler(request: Request, exc: APIException):
    """Handle custom API exceptions"""
    request_id = getattr(request.state, 'request_id', str(uuid.uuid4()))
    logger.error(f"[{request_id}] API Error: {exc.error_code} - {exc.message}")
    
    error_response = ErrorResponse(
        error=ErrorDetail(
            error_code=exc.error_code,
            message=exc.message,
            field=getattr(exc, 'field', None),
            request_id=request_id
        )
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict()
    )

@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """Handle validation errors"""
    request_id = getattr(request.state, 'request_id', str(uuid.uuid4()))
    logger.warning(f"[{request_id}] Validation Error: {exc.message}")
    
    error_response = ErrorResponse(
        error=ErrorDetail(
            error_code=exc.error_code,
            message=exc.message,
            field=exc.field,
            request_id=request_id
        )
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    request_id = getattr(request.state, 'request_id', str(uuid.uuid4()))
    logger.error(f"[{request_id}] Unexpected error: {str(exc)}", exc_info=True)
    
    error_response = ErrorResponse(
        error=ErrorDetail(
            error_code="INTERNAL_ERROR",
            message="An unexpected error occurred. Please try again later.",
            request_id=request_id
        )
    )
    
    return JSONResponse(
        status_code=500,
        content=error_response.dict()
    )

# --- Middleware moved to app/middleware/ ---

# --- Prompt Template moved to LLMService ---

# --- Rate limiting dependency ---
def check_rate_limit(client_ip: str = Depends(lambda: "default")):
    """Rate limiting dependency using RateLimitService"""
    return rate_limit_service.check_rate_limit(client_ip)

# --- Startup event ---
@app.on_event("startup")
async def startup_event():
    """Initialize all services on startup"""
    try:
        # Initialize LLM service
        openai_config = config_service.get_openai_config()
        llm_service.initialize(openai_config["api_key"])
        
        # Initialize database service if configured
        if config_service.is_supabase_configured():
            supabase_config = config_service.get_supabase_config()
            database_service.initialize(supabase_config["url"], supabase_config["key"])
        else:
            logger.warning("⚠️ Supabase not configured - database features disabled")
            
        logger.info("✅ All services initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")
        raise APIException(f"Application startup failed: {str(e)}", "STARTUP_ERROR", 500)

# --- Endpoints moved to routers ---
