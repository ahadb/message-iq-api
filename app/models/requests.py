"""
Request models for the Email-Slack Automation API
"""

from pydantic import BaseModel, Field, validator
from typing import List

# Constants
MAX_MESSAGE_COUNT = 100
MAX_TEXT_LENGTH = 10000


class Message(BaseModel):
    """Individual message model"""
    sender: str = Field(..., min_length=1, max_length=100, description="Message sender identifier")
    text: str = Field(..., min_length=1, max_length=MAX_TEXT_LENGTH, description="Message content")
    
    @validator('sender')
    def validate_sender(cls, v):
        if not v or not v.strip():
            raise ValueError("Sender cannot be empty")
        return v.strip()
    
    @validator('text')
    def validate_text(cls, v):
        if not v or not v.strip():
            raise ValueError("Message text cannot be empty")
        if len(v) > MAX_TEXT_LENGTH:
            raise ValueError(f"Message text too long. Maximum length: {MAX_TEXT_LENGTH}")
        return v.strip()


class SummarizeRequest(BaseModel):
    """Request model for message summarization"""
    source: str = Field(..., min_length=1, max_length=50, description="Source identifier for the messages")
    messages: List[Message] = Field(..., min_items=1, max_items=MAX_MESSAGE_COUNT, description="List of messages to summarize")
    
    @validator('source')
    def validate_source(cls, v):
        if not v or not v.strip():
            raise ValueError("Source cannot be empty")
        return v.strip()
    
    @validator('messages')
    def validate_messages(cls, v):
        if not v:
            raise ValueError("At least one message is required")
        if len(v) > MAX_MESSAGE_COUNT:
            raise ValueError(f"Too many messages. Maximum count: {MAX_MESSAGE_COUNT}")
        return v
