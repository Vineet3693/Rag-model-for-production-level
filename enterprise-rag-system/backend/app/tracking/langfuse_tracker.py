"""LangFuse tracker for self-hosted RAG observability."""
import logging
import os
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


class LangFuseTracker:
    """Track RAG pipeline execution with LangFuse (self-hosted)."""
    
    def __init__(
        self,
        public_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        host: Optional[str] = None,
    ):
        self.public_key = public_key or os.getenv("LANGFUSE_PUBLIC_KEY")
        self.secret_key = secret_key or os.getenv("LANGFUSE_SECRET_KEY")
        self.host = host or os.getenv("LANGFUSE_HOST", "http://localhost:3000")
        self.initialized = False
        self.langfuse = None
        
        self._initialize()
    
    def _initialize(self):
        """Initialize LangFuse client."""
        if not self.public_key or not self.secret_key:
            logger.warning("LangFuse credentials not provided. Tracking disabled.")
            return
        
        try:
            from langfuse import Langfuse
            
            self.langfuse = Langfuse(
                public_key=self.public_key,
                secret_key=self.secret_key,
                host=self.host,
            )
            
            self.initialized = True
            logger.info(f"LangFuse initialized at {self.host}")
        except ImportError:
            logger.warning("LangFuse not installed. Install with: pip install langfuse")
        except Exception as e:
            logger.error(f"Failed to initialize LangFuse: {str(e)}")
    
    def trace_query(
        self,
        query: str,
        answer: str,
        contexts: List[str],
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[str]:
        """
        Trace a complete query through the RAG pipeline.
        
        Args:
            query: User's question
            answer: Generated answer
            contexts: Retrieved contexts
            user_id: Optional user ID
            session_id: Optional session ID
            metadata: Additional metadata
        
        Returns:
            Trace ID if successful
        """
        if not self.initialized:
            return None
        
        try:
            # Create trace
            trace = self.langfuse.trace(
                name="rag_query",
                input={"query": query},
                output={"answer": answer},
                user_id=user_id or "anonymous",
                session_id=session_id,
                metadata=metadata or {},
                tags=["rag", "query"],
            )
            
            # Add generation span
            generation = trace.generation(
                name="llm_generation",
                input={"query": query, "contexts": contexts},
                output=answer,
                metadata={
                    "context_count": len(contexts),
                },
            )
            
            # Add retrieval span
            trace.span(
                name="retrieval",
                input={"query": query},
                output={"contexts": contexts[:5]},  # First 5 for brevity
                metadata={"total_contexts": len(contexts)},
            )
            
            # Flush to ensure data is sent
            self.langfuse.flush()
            
            logger.info(f"Logged query trace to LangFuse with ID: {trace.id}")
            return trace.id
            
        except Exception as e:
            logger.error(f"Failed to log trace to LangFuse: {str(e)}")
            return None
    
    def score_trace(
        self,
        trace_id: str,
        name: str,
        value: float,
        comment: Optional[str] = None,
    ) -> bool:
        """
        Add a score to a trace.
        
        Args:
            trace_id: ID of the trace
            name: Score name (e.g., "faithfulness", "relevancy")
            value: Score value (0-1)
            comment: Optional comment
        
        Returns:
            True if successful
        """
        if not self.initialized or not trace_id:
            return False
        
        try:
            self.langfuse.score(
                trace_id=trace_id,
                name=name,
                value=value,
                comment=comment,
            )
            
            logger.info(f"Added score '{name}={value}' to trace {trace_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add score: {str(e)}")
            return False
    
    def log_user_feedback(
        self,
        trace_id: str,
        feedback_type: str,  # "thumbs_up" or "thumbs_down"
        comment: Optional[str] = None,
    ) -> bool:
        """
        Log user feedback (thumbs up/down).
        
        Args:
            trace_id: ID of the trace
            feedback_type: Type of feedback
            comment: Optional comment
        
        Returns:
            True if successful
        """
        score_value = 1.0 if feedback_type == "thumbs_up" else 0.0
        
        return self.score_trace(
            trace_id=trace_id,
            name="user_feedback",
            value=score_value,
            comment=comment,
        )
    
    def get_trace(self, trace_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a trace by ID.
        
        Args:
            trace_id: ID of the trace
        
        Returns:
            Trace data if found
        """
        if not self.initialized:
            return None
        
        try:
            trace = self.langfuse.get_trace(trace_id)
            return {
                "id": trace.id,
                "timestamp": trace.timestamp,
                "input": trace.input,
                "output": trace.output,
                "metadata": trace.metadata,
            }
        except Exception as e:
            logger.error(f"Failed to get trace: {str(e)}")
            return None
    
    def shutdown(self):
        """Shutdown LangFuse client gracefully."""
        if self.langfuse:
            self.langfuse.flush()
            logger.info("LangFuse client shut down")
