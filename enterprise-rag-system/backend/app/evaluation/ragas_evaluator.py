"""RAGAS evaluator for RAG system quality metrics."""
import logging
from typing import Dict, Any, List, Optional
from datasets import Dataset

logger = logging.getLogger(__name__)


class RagasEvaluator:
    """Evaluate RAG pipeline using RAGAS metrics."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.metrics = []
        self._initialize_metrics()
    
    def _initialize_metrics(self):
        """Initialize RAGAS metrics."""
        try:
            from ragas import evaluate
            from ragas.metrics import (
                faithfulness,
                answer_relevancy,
                context_precision,
                context_recall,
                answer_similarity,
            )
            
            self.metrics = [
                faithfulness,
                answer_relevancy,
                context_precision,
                context_recall,
                answer_similarity,
            ]
            self.evaluate_func = evaluate
            logger.info("RAGAS metrics initialized successfully")
        except ImportError:
            logger.warning("RAGAS not installed. Install with: pip install ragas")
            self.evaluate_func = None
    
    def evaluate(
        self,
        questions: List[str],
        answers: List[str],
        contexts: List[List[str]],
        ground_truths: Optional[List[List[str]]] = None,
    ) -> Dict[str, Any]:
        """
        Evaluate RAG outputs using RAGAS metrics.
        
        Args:
            questions: List of user queries
            answers: List of generated answers
            contexts: List of retrieved contexts for each query
            ground_truths: Optional list of expected answers
        
        Returns:
            Dictionary containing metric scores
        """
        if not self.evaluate_func:
            return {"error": "RAGAS not available"}
        
        # Prepare dataset
        data = {
            "question": questions,
            "answer": answers,
            "contexts": contexts,
        }
        
        if ground_truths:
            data["ground_truths"] = ground_truths
        
        dataset = Dataset.from_dict(data)
        
        # Run evaluation
        try:
            result = self.evaluate_func(
                dataset=dataset,
                metrics=self.metrics,
            )
            
            scores = result.to_pandas().to_dict(orient="records")[0] if len(result) > 0 else {}
            
            logger.info(f"RAGAS evaluation completed: {scores}")
            return {
                "faithfulness": scores.get("faithfulness", 0),
                "answer_relevancy": scores.get("answer_relevancy", 0),
                "context_precision": scores.get("context_precision", 0),
                "context_recall": scores.get("context_recall", 0),
                "answer_similarity": scores.get("answer_similarity", 0),
            }
        except Exception as e:
            logger.error(f"RAGAS evaluation failed: {str(e)}")
            return {"error": str(e)}
    
    def evaluate_single(
        self,
        question: str,
        answer: str,
        contexts: List[str],
        ground_truth: Optional[str] = None,
    ) -> Dict[str, float]:
        """Evaluate a single query-response pair."""
        return self.evaluate(
            questions=[question],
            answers=[answer],
            contexts=[contexts],
            ground_truths=[[ground_truth]] if ground_truth else None,
        )
    
    def get_metric_names(self) -> List[str]:
        """Get list of available metric names."""
        return [
            "faithfulness",
            "answer_relevancy",
            "context_precision",
            "context_recall",
            "answer_similarity",
        ]
