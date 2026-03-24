"""
Query Endpoint - POST /api/v1/query
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
import time

router = APIRouter()


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    use_hybrid: bool = True
    include_sources: bool = True
    user_id: Optional[str] = None


class SourceDocument(BaseModel):
    content: str
    metadata: dict
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: Optional[List[SourceDocument]] = None
    query_time_ms: float
    model_used: str
    confidence_score: Optional[float] = None


@router.post("", response_model=QueryResponse)
async def handle_query(
    request: QueryRequest,
):
    """
    Process a RAG query and return an answer with sources.
    
    This endpoint:
    1. Rewrites the query if needed (HyDE)
    2. Retrieves relevant documents (hybrid: dense + sparse)
    3. Reranks results
    4. Generates answer using Groq LLM
    5. Returns formatted response
    """
    start_time = time.time()
    
    try:
        # Get RAG pipeline from app state
        from main import app
        rag_pipeline = app.state.rag_pipeline
        
        # Execute RAG pipeline
        result = await rag_pipeline.execute(
            query=request.query,
            top_k=request.top_k,
            use_hybrid=request.use_hybrid,
            user_id=request.user_id,
        )
        
        query_time_ms = (time.time() - start_time) * 1000
        
        # Format response
        sources = []
        if request.include_sources and result.get("sources"):
            for doc in result["sources"]:
                sources.append(SourceDocument(
                    content=doc.get("content", "")[:500],  # Truncate
                    metadata=doc.get("metadata", {}),
                    score=doc.get("score", 0.0),
                ))
        
        return QueryResponse(
            answer=result.get("answer", ""),
            sources=sources if sources else None,
            query_time_ms=query_time_ms,
            model_used=result.get("model_used", "llama3-70b"),
            confidence_score=result.get("confidence_score"),
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Query processing failed: {str(e)}"
        )


@router.post("/stream")
async def stream_query(request: QueryRequest):
    """
    Stream a RAG query response (SSE).
    """
    # TODO: Implement streaming response
    raise HTTPException(
        status_code=501,
        detail="Streaming not yet implemented"
    )
