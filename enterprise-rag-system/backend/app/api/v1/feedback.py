"""
Feedback Endpoint - POST /api/v1/feedback
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class FeedbackRequest(BaseModel):
    query_id: str
    rating: int  # 1-5 stars or -1/1 for thumbs down/up
    comment: Optional[str] = None
    is_helpful: Optional[bool] = None


class FeedbackResponse(BaseModel):
    status: str
    message: str


@router.post("", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    Submit feedback for a query response.
    """
    try:
        # TODO: Save to Firestore
        # from app.firebase.firestore_client import save_feedback
        # await save_feedback(request.dict())
        
        return FeedbackResponse(
            status="success",
            message="Feedback recorded successfully"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save feedback: {str(e)}"
        )
