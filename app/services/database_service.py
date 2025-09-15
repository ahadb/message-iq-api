"""
Database Service for Supabase operations
"""

import logging
from typing import List, Dict, Any, Optional
from supabase import create_client, Client

from app.models import DatabaseError, Message, SummarizeRequest

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for handling database operations"""
    
    def __init__(self):
        self.supabase: Optional[Client] = None
        self.is_connected = False
    
    def initialize(self, url: str, key: str) -> None:
        """Initialize the database service with Supabase credentials"""
        try:
            self.supabase = create_client(url, key)
            # Test connection
            self.supabase.table("messages").select("id").limit(1).execute()
            self.is_connected = True
            logger.info("✅ Supabase client initialized and tested")
        except Exception as e:
            logger.error(f"❌ Supabase connection failed: {e}")
            self.supabase = None
            self.is_connected = False
            raise DatabaseError(f"Database connection failed: {str(e)}")
    
    def is_available(self) -> bool:
        """Check if database is available"""
        return self.supabase is not None and self.is_connected
    
    def test_connection(self) -> bool:
        """Test database connection"""
        if not self.supabase:
            return False
        
        try:
            self.supabase.table("messages").select("id").limit(1).execute()
            return True
        except Exception as e:
            logger.warning(f"Database connection test failed: {e}")
            return False
    
    def save_messages_and_summary(
        self, 
        request: SummarizeRequest, 
        summary_data: Dict[str, Any]
    ) -> bool:
        """Save messages and summary to database"""
        if not self.is_available():
            logger.warning("Database not available, skipping save operation")
            return False
        
        try:
            message_ids = []
            
            # Insert messages
            for message in request.messages:
                result = self.supabase.table("messages").insert({
                    "source": request.source,
                    "sender": message.sender,
                    "content": message.text
                }).execute()
                
                if result.data:
                    message_ids.append(result.data[0]["id"])
            
            # Insert summary if we have message IDs
            if message_ids:
                self.supabase.table("summaries").insert({
                    "message_ids": message_ids,
                    "summary": summary_data.get("summary", ""),
                    "decisions": summary_data.get("decisions", []),
                    "issues": summary_data.get("issues", []),
                    "reminders": summary_data.get("reminders", [])
                }).execute()
                
                logger.info(f"Saved {len(message_ids)} messages + summary to Supabase")
                return True
            
            return False
            
        except Exception as e:
            logger.warning(f"Failed to save to Supabase: {e}")
            return False
