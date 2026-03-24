"""Query Models"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    use_cache: bool = True
    session_id: Optional[str] = None


class QueryResponse(BaseModel):
    query: str
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float
    response_time: float
    session_id: Optional[str] = None


class FeedbackRequest(BaseModel):
    query_id: str
    feedback_type: str  # "thumbs_up" or "thumbs_down"
    comment: Optional[str] = None
