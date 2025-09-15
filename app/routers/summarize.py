"""
Summarize router for message summarization endpoints
"""

import time
import logging
from typing import List, Union
from fastapi import APIRouter, Request, Depends

from app.models import (
    SummarizeRequest,
    SummarizeResponse,
    SummarizeData,
    SummarizeMeta,
    ValidationError,
    APIException,
    LLMError
)
from app.services import LLMService, DatabaseService
from app.dependencies import get_llm_service, get_database_service

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1", tags=["summarize"])


@router.post("/summarize", 
             summary="Summarize messages using AI",
             description="Process a batch of messages and return an AI-generated summary with categorized insights. Accepts either a single object or an array with one object.",
             response_description="Summary with decisions, issues, and reminders")
async def summarize(
    request_data: Union[SummarizeRequest, List[SummarizeRequest]], 
    request: Request,
    llm_service: LLMService = Depends(get_llm_service),
    database_service: DatabaseService = Depends(get_database_service)
):
    """Summarize a batch of messages using AI"""
    request_id = request.state.request_id
    
    # Handle both single object and array formats
    if isinstance(request_data, list):
        if len(request_data) == 0:
            raise ValidationError("Request array cannot be empty")
        if len(request_data) > 1:
            raise ValidationError("Only one request object allowed in array")
        req = request_data[0]
    else:
        req = request_data
    
    # Validate LLM service is initialized
    if not llm_service.is_initialized():
        raise APIException("LLM service not initialized", "SERVICE_UNAVAILABLE", 503)

    logger.info(f"[{request_id}] Summarizing {len(req.messages)} messages from {req.source}")

    # Format messages for LLM
    try:
        formatted = "\n".join([f"{m.sender}: {m.text}" for m in req.messages])
    except Exception as e:
        logger.error(f"[{request_id}] Error formatting messages: {e}")
        raise ValidationError("Failed to format messages for processing")

    # Process with LLM service
    try:
        start_time = time.time()
        metadata = {
            "source": req.source, 
            "message_count": len(req.messages), 
            "request_id": request_id
        }
        parsed = llm_service.summarize_messages(formatted, metadata)
        llm_time = time.time() - start_time
        logger.info(f"[{request_id}] LLM completed in {llm_time:.2f}s")
    except Exception as e:
        logger.error(f"[{request_id}] LLM error: {str(e)}")
        raise LLMError(f"AI processing failed: {str(e)}")

    # Save to database using database service
    saved = database_service.save_messages_and_summary(req, parsed)

    return SummarizeResponse(
        success=True,
        data=SummarizeData(
            summary=parsed.get("summary", ""),
            decisions=parsed.get("decisions", []),
            issues=parsed.get("issues", []),
            reminders=parsed.get("reminders", [])
        ),
        meta=SummarizeMeta(
            saved=saved,
            request_id=request_id,
            processing_time=llm_time,
            message_count=len(req.messages)
        )
    )
