"""LangSmith tracker for RAG chain tracing and monitoring."""
import logging
import os
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


class LangSmithTracker:
    """Track RAG pipeline execution with LangSmith."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        project_name: Optional[str] = None,
        endpoint: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("LANGCHAIN_API_KEY")
        self.project_name = project_name or os.getenv("LANGCHAIN_PROJECT", "enterprise-rag")
        self.endpoint = endpoint or "https://api.smith.langchain.com"
        self.initialized = False
        self.tracer = None
        
        self._initialize()
    
    def _initialize(self):
        """Initialize LangSmith tracer."""
        if not self.api_key:
            logger.warning("LangSmith API key not provided. Tracking disabled.")
            return
        
        try:
            from langsmith import Client
            from langchain_core.tracers.langchain import LangChainTracer
            
            self.client = Client(api_key=self.api_key, api_url=self.endpoint)
            self.tracer = LangChainTracer(project_name=self.project_name)
            
            self.initialized = True
            logger.info(f"LangSmith initialized for project: {self.project_name}")
        except ImportError:
            logger.warning("LangSmith not installed. Install with: pip install langsmith langchain-core")
        except Exception as e:
            logger.error(f"Failed to initialize LangSmith: {str(e)}")
    
    def trace_run(
        self,
        run_name: str,
        inputs: Dict[str, Any],
        outputs: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
    ) -> Optional[str]:
        """
        Log a complete run to LangSmith.
        
        Args:
            run_name: Name of the run
            inputs: Input data
            outputs: Output data (if available)
            metadata: Additional metadata
            tags: Tags for categorization
        
        Returns:
            Run ID if successful
        """
        if not self.initialized:
            return None
        
        try:
            from langsmith import traceable
            
            # Create run
            run_id = self.client.create_run(
                name=run_name,
                inputs=inputs,
                outputs=outputs,
                run_type="chain",
                project_name=self.project_name,
                metadata=metadata or {},
                tags=tags or [],
            )
            
            logger.info(f"Logged run '{run_name}' to LangSmith with ID: {run_id.id}")
            return str(run_id.id)
            
        except Exception as e:
            logger.error(f"Failed to log run to LangSmith: {str(e)}")
            return None
    
    def trace_query(
        self,
        query: str,
        answer: str,
        contexts: List[str],
        retrieval_time: float,
        generation_time: float,
        user_id: Optional[str] = None,
    ) -> Optional[str]:
        """
        Trace a complete query through the RAG pipeline.
        
        Args:
            query: User's question
            answer: Generated answer
            contexts: Retrieved contexts
            retrieval_time: Time spent on retrieval
            generation_time: Time spent on generation
            user_id: Optional user ID
        
        Returns:
            Run ID
        """
        return self.trace_run(
            run_name="rag_query",
            inputs={"query": query},
            outputs={
                "answer": answer,
                "context_count": len(contexts),
            },
            metadata={
                "user_id": user_id or "anonymous",
                "retrieval_time_ms": retrieval_time * 1000,
                "generation_time_ms": generation_time * 1000,
                "total_time_ms": (retrieval_time + generation_time) * 1000,
                "contexts_sample": contexts[:3] if contexts else [],  # First 3 contexts
            },
            tags=["rag", "query", user_id or "anonymous"],
        )
    
    def log_feedback(
        self,
        run_id: str,
        score: float,
        comment: Optional[str] = None,
        key: str = "quality",
    ) -> bool:
        """
        Log feedback for a run.
        
        Args:
            run_id: ID of the run
            score: Feedback score (0-1)
            comment: Optional comment
            key: Feedback metric key
        
        Returns:
            True if successful
        """
        if not self.initialized or not run_id:
            return False
        
        try:
            self.client.create_feedback(
                run_id=run_id,
                key=key,
                score=score,
                comment=comment,
            )
            
            logger.info(f"Logged feedback for run {run_id}: {key}={score}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to log feedback: {str(e)}")
            return False
    
    def get_run_stats(self, limit: int = 100) -> Dict[str, Any]:
        """
        Get statistics about recent runs.
        
        Args:
            limit: Number of runs to analyze
        
        Returns:
            Dictionary with run statistics
        """
        if not self.initialized:
            return {"error": "LangSmith not initialized"}
        
        try:
            runs = list(self.client.list_runs(
                project_name=self.project_name,
                limit=limit,
            ))
            
            if not runs:
                return {"total_runs": 0}
            
            # Calculate stats
            total = len(runs)
            successful = sum(1 for r in runs if r.outputs is not None)
            
            return {
                "total_runs": total,
                "successful_runs": successful,
                "success_rate": successful / total if total > 0 else 0,
                "project_name": self.project_name,
            }
            
        except Exception as e:
            logger.error(f"Failed to get run stats: {str(e)}")
            return {"error": str(e)}
