"""
LLM Service for AI processing operations
"""

import json
import logging
from typing import Dict, Any
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain

from app.models import LLMError

logger = logging.getLogger(__name__)


class LLMService:
    """Service for handling LLM operations"""
    
    def __init__(self):
        self.llm = None
        self.chain = None
        self.prompt = None
    
    def initialize(self, api_key: str) -> None:
        """Initialize the LLM service with OpenAI API key"""
        try:
            self.prompt = PromptTemplate(
                input_variables=["messages"],
                template="""
                You are an assistant that summarizes batches of messages into clear categories.

                Messages:
                {messages}

                Return ONLY a valid JSON object with this schema:
                {{
                  "summary": string,
                  "decisions": [string],
                  "issues": [string],
                  "reminders": [string]
                }}

                - Do NOT include ```json or ``` fences.
                - Do NOT include extra text or explanations.
                - Output must be strict JSON only.
                """
            )
            
            self.llm = ChatOpenAI(
                model="gpt-4o-mini",
                temperature=0,
                api_key=api_key,
                tags=["email-summarization"]
            )
            
            self.chain = LLMChain(
                llm=self.llm, 
                prompt=self.prompt, 
                tags=["email-summarization-chain"]
            )
            
            logger.info("✅ ChatOpenAI + LLMChain initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize LLM service: {e}")
            raise LLMError(f"LLM initialization failed: {str(e)}")
    
    def is_initialized(self) -> bool:
        """Check if the LLM service is initialized"""
        return self.chain is not None
    
    def safe_parse_llm(self, result: str) -> Dict[str, Any]:
        """Safely parse LLM result, with fallback for invalid JSON"""
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            logger.warning("LLM returned invalid JSON. Using fallback response.")
            return {
                "summary": result, 
                "decisions": [], 
                "issues": [], 
                "reminders": []
            }
    
    def summarize_messages(self, messages: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize formatted messages using LLM"""
        if not self.is_initialized():
            raise LLMError("LLM service not initialized")
        
        try:
            result = self.chain.run(
                messages=messages,
                tags=["summarize-endpoint"],
                metadata=metadata
            )
            return self.safe_parse_llm(result)
        except Exception as e:
            logger.error(f"LLM processing error: {str(e)}")
            raise LLMError(f"AI processing failed: {str(e)}")
