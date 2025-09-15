"""
Response models for the Email-Slack Automation API
"""

import time
from pydantic import BaseModel, Field
from typing import Optional, List


class ErrorDetail(BaseModel):
    """Error detail model"""
    error_code: str
    message: str
    field: Optional[str] = None
    request_id: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: ErrorDetail
    timestamp: str = Field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ"))


class SummarizeData(BaseModel):
    """Data portion of summarize response"""
    summary: str
    decisions: List[str]
    issues: List[str]
    reminders: List[str]


class SummarizeMeta(BaseModel):
    """Metadata portion of summarize response"""
    saved: bool
    request_id: str
    processing_time: float
    message_count: int


class SummarizeResponse(BaseModel):
    """Response model for message summarization"""
    success: bool = True
    data: SummarizeData
    meta: SummarizeMeta


class HealthServices(BaseModel):
    """Health check services status"""
    api: bool
    llm: bool
    database: bool


class HealthResponse(BaseModel):
    """Health check response model"""
    status: str
    timestamp: str
    services: HealthServices
    error: Optional[str] = None
    database_error: Optional[str] = None


class DebugEnvironment(BaseModel):
    """Environment variables status"""
    OPENAI_API_KEY: str
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str


class DebugConfig(BaseModel):
    """Configuration values"""
    max_requests_per_minute: int
    max_message_count: int
    max_text_length: int


class DebugResponse(BaseModel):
    """Debug response model"""
    environment: DebugEnvironment
    config: DebugConfig


class RootResponse(BaseModel):
    """Root endpoint response model"""
    status: str
    service: str
    version: str
    timestamp: str
