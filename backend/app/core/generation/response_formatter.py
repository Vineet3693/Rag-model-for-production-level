"""
Response Formatter Module
Formats final responses for consistency
"""
from typing import Dict, Any, List, Optional
import json


class ResponseFormatter:
    """
    Formats RAG responses consistently
    """
    
    def format_response(
        self,
        answer: str,
        sources: List[Dict[str, Any]],
        query: str,
        confidence: float = None
    ) -> Dict[str, Any]:
        """Format complete response"""
        formatted_sources = []
        for source in sources:
            formatted_sources.append({
                "id": source.get('id'),
                "title": source.get('metadata', {}).get('filename', 'Unknown'),
                "snippet": source.get('content', '')[:200] + "..." if len(source.get('content', '')) > 200 else source.get('content', ''),
            })
        
        return {
            "query": query,
            "answer": answer,
            "sources": formatted_sources,
            "confidence": confidence or self._estimate_confidence(answer, sources),
            "metadata": {
                "source_count": len(sources),
                "has_citations": len(sources) > 0,
            }
        }
    
    def _estimate_confidence(self, answer: str, sources: List) -> float:
        """Estimate confidence score"""
        if not sources:
            return 0.3
        
        base_confidence = 0.7
        if len(answer) > 50:
            base_confidence += 0.1
        if len(sources) > 2:
            base_confidence += 0.1
        
        return min(base_confidence, 0.95)
    
    def format_error_response(self, error: str, query: str = None) -> Dict[str, Any]:
        """Format error response"""
        return {
            "query": query,
            "answer": "I apologize, but I encountered an error processing your request.",
            "error": error,
            "sources": [],
            "confidence": 0.0
        }
    
    def format_streaming_chunk(self, chunk: str, done: bool = False) -> str:
        """Format chunk for streaming"""
        return json.dumps({
            "chunk": chunk,
            "done": done
        })
