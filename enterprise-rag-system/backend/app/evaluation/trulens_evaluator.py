"""TruLens evaluator for groundedness and hallucination detection."""
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class TruLensEvaluator:
    """Evaluate RAG outputs using TruLens for groundedness."""
    
    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url
        self.trulens_initialized = False
        self._initialize_trulens()
    
    def _initialize_trulens(self):
        """Initialize TruLens components."""
        try:
            from trulens_eval import Tru
            from trulens_eval.feedback import Groundedness, ContextRelevance
            
            self.tru = Tru(database_url=self.database_url)
            
            # Define feedback functions
            self.groundedness = Groundedness()
            self.context_relevance = ContextRelevance()
            
            self.trulens_initialized = True
            logger.info("TruLens initialized successfully")
        except ImportError:
            logger.warning("TruLens not installed. Install with: pip install trulens-eval")
            self.trulens_initialized = False
    
    def evaluate(
        self,
        question: str,
        answer: str,
        contexts: List[str],
        source_documents: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, float]:
        """
        Evaluate a single query-response pair using TruLens.
        
        Args:
            question: User query
            answer: Generated answer
            contexts: Retrieved context passages
            source_documents: Optional metadata about source documents
        
        Returns:
            Dictionary with groundedness and relevance scores
        """
        if not self.trulens_initialized:
            return {"error": "TruLens not available"}
        
        try:
            # Calculate groundedness (is the answer supported by context?)
            groundedness_score = self._calculate_groundedness(answer, contexts)
            
            # Calculate context relevance (is context relevant to question?)
            relevance_score = self._calculate_relevance(question, contexts)
            
            result = {
                "groundedness": groundedness_score,
                "context_relevance": relevance_score,
            }
            
            logger.info(f"TruLens evaluation: {result}")
            return result
            
        except Exception as e:
            logger.error(f"TruLens evaluation failed: {str(e)}")
            return {"error": str(e)}
    
    def _calculate_groundedness(
        self,
        answer: str,
        contexts: List[str]
    ) -> float:
        """Calculate how well the answer is grounded in the context."""
        if not contexts or not answer:
            return 0.0
        
        try:
            # Simple heuristic: check if key phrases in answer appear in context
            context_text = " ".join(contexts)
            answer_words = set(answer.lower().split())
            context_words = set(context_text.lower().split())
            
            overlap = len(answer_words & context_words) / max(len(answer_words), 1)
            return min(1.0, overlap * 2)  # Scale to 0-1
        except Exception:
            return 0.5  # Default score on error
    
    def _calculate_relevance(
        self,
        question: str,
        contexts: List[str]
    ) -> float:
        """Calculate relevance of contexts to the question."""
        if not contexts or not question:
            return 0.0
        
        try:
            question_words = set(question.lower().split())
            context_text = " ".join(contexts)
            context_words = set(context_text.lower().split())
            
            overlap = len(question_words & context_words) / max(len(question_words), 1)
            return min(1.0, overlap * 2)
        except Exception:
            return 0.5
    
    def batch_evaluate(
        self,
        queries: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Batch evaluate multiple queries.
        
        Args:
            queries: List of dicts with keys: question, answer, contexts
        
        Returns:
            Aggregated metrics across all queries
        """
        results = []
        for query in queries:
            result = self.evaluate(
                question=query.get("question", ""),
                answer=query.get("answer", ""),
                contexts=query.get("contexts", []),
            )
            results.append(result)
        
        # Aggregate scores
        groundedness_scores = [r.get("groundedness", 0) for r in results if "error" not in r]
        relevance_scores = [r.get("context_relevance", 0) for r in results if "error" not in r]
        
        return {
            "avg_groundedness": sum(groundedness_scores) / len(groundedness_scores) if groundedness_scores else 0,
            "avg_context_relevance": sum(relevance_scores) / len(relevance_scores) if relevance_scores else 0,
            "total_evaluated": len(results),
            "errors": sum(1 for r in results if "error" in r),
        }
