"""Firebase Analytics Client"""
from typing import Dict, Any
from datetime import datetime


class FirebaseAnalyticsClient:
    def __init__(self):
        self.events = []
    
    async def log_event(self, event_name: str, params: Dict[str, Any], user_uid: str = None):
        event = {
            "event_name": event_name,
            "params": params,
            "user_uid": user_uid,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.events.append(event)
        return True
    
    async def log_query(self, query: str, user_uid: str, response_time: float):
        return await self.log_event("query_executed", {
            "query_length": len(query),
            "response_time_ms": response_time * 1000
        }, user_uid)
    
    async def log_document_upload(self, filename: str, file_size: int, user_uid: str):
        return await self.log_event("document_uploaded", {
            "filename": filename,
            "file_size": file_size
        }, user_uid)
    
    async def log_feedback(self, query_id: str, feedback_type: str, user_uid: str):
        return await self.log_event("feedback_received", {
            "query_id": query_id,
            "feedback_type": feedback_type
        }, user_uid)
