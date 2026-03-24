"""Score aggregator for combining evaluation metrics from multiple sources."""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ScoreAggregator:
    """Aggregate and combine scores from multiple evaluation frameworks."""
    
    def __init__(self):
        self.weights = {
            "ragas": 0.4,
            "trulens": 0.3,
            "deepeval": 0.3,
        }
    
    def aggregate(
        self,
        ragas_scores: Optional[Dict[str, float]] = None,
        trulens_scores: Optional[Dict[str, float]] = None,
        deepeval_scores: Optional[Dict[str, Any]] = None,
        custom_weights: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """
        Aggregate scores from multiple evaluation frameworks.
        
        Args:
            ragas_scores: Scores from RAGAS evaluator
            trulens_scores: Scores from TruLens evaluator
            deepeval_scores: Scores from DeepEval tests
            custom_weights: Optional custom weights for each framework
        
        Returns:
            Combined score report
        """
        if custom_weights:
            self.weights = custom_weights
        
        # Normalize scores to 0-1 scale
        normalized_scores = {}
        
        if ragas_scores and "error" not in ragas_scores:
            normalized_scores["ragas"] = self._normalize_ragas(ragas_scores)
        
        if trulens_scores and "error" not in trulens_scores:
            normalized_scores["trulens"] = self._normalize_trulens(trulens_scores)
        
        if deepeval_scores and "error" not in deepeval_scores:
            normalized_scores["deepeval"] = self._normalize_deepeval(deepeval_scores)
        
        # Calculate weighted average
        overall_score = self._calculate_weighted_average(normalized_scores)
        
        # Generate report
        report = {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_score": overall_score,
            "framework_scores": normalized_scores,
            "weights_used": self.weights,
            "metrics_breakdown": self._get_metrics_breakdown(normalized_scores),
            "quality_tier": self._assign_quality_tier(overall_score),
        }
        
        logger.info(f"Score aggregation completed: overall={overall_score:.2f}")
        return report
    
    def _normalize_ragas(self, scores: Dict[str, float]) -> Dict[str, float]:
        """Normalize RAGAS scores to 0-1 scale."""
        metrics = [
            scores.get("faithfulness", 0),
            scores.get("answer_relevancy", 0),
            scores.get("context_precision", 0),
            scores.get("context_recall", 0),
            scores.get("answer_similarity", 0),
        ]
        
        valid_metrics = [m for m in metrics if m is not None]
        avg_score = sum(valid_metrics) / len(valid_metrics) if valid_metrics else 0
        
        return {
            "average": min(1.0, max(0.0, avg_score)),
            "metrics": {
                "faithfulness": scores.get("faithfulness", 0),
                "answer_relevancy": scores.get("answer_relevancy", 0),
                "context_precision": scores.get("context_precision", 0),
                "context_recall": scores.get("context_recall", 0),
                "answer_similarity": scores.get("answer_similarity", 0),
            }
        }
    
    def _normalize_trulens(self, scores: Dict[str, float]) -> Dict[str, float]:
        """Normalize TruLens scores to 0-1 scale."""
        groundedness = scores.get("groundedness", 0)
        relevance = scores.get("context_relevance", 0)
        
        avg_score = (groundedness + relevance) / 2
        
        return {
            "average": min(1.0, max(0.0, avg_score)),
            "metrics": {
                "groundedness": groundedness,
                "context_relevance": relevance,
            }
        }
    
    def _normalize_deepeval(self, scores: Dict[str, Any]) -> Dict[str, float]:
        """Normalize DeepEval scores to 0-1 scale."""
        faithfulness = scores.get("faithfulness", {})
        relevancy = scores.get("answer_relevancy", {})
        
        f_score = faithfulness.get("score", 0) if isinstance(faithfulness, dict) else 0
        r_score = relevancy.get("score", 0) if isinstance(relevancy, dict) else 0
        
        avg_score = (f_score + r_score) / 2
        
        return {
            "average": min(1.0, max(0.0, avg_score)),
            "metrics": {
                "faithfulness": f_score,
                "answer_relevancy": r_score,
            },
            "passed": scores.get("passed", False),
        }
    
    def _calculate_weighted_average(self, normalized_scores: Dict[str, Dict]) -> float:
        """Calculate weighted average across frameworks."""
        if not normalized_scores:
            return 0.0
        
        total_weight = 0
        weighted_sum = 0
        
        for framework, data in normalized_scores.items():
            weight = self.weights.get(framework, 0.33)
            score = data.get("average", 0)
            
            weighted_sum += weight * score
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _get_metrics_breakdown(self, normalized_scores: Dict[str, Dict]) -> Dict[str, List[float]]:
        """Get breakdown of individual metrics across frameworks."""
        breakdown = {}
        
        for framework, data in normalized_scores.items():
            metrics = data.get("metrics", {})
            for metric_name, value in metrics.items():
                if metric_name not in breakdown:
                    breakdown[metric_name] = []
                breakdown[metric_name].append(value)
        
        return breakdown
    
    def _assign_quality_tier(self, score: float) -> str:
        """Assign quality tier based on overall score."""
        if score >= 0.9:
            return "EXCELLENT"
        elif score >= 0.8:
            return "GOOD"
        elif score >= 0.7:
            return "ACCEPTABLE"
        elif score >= 0.6:
            return "NEEDS_IMPROVEMENT"
        else:
            return "POOR"
    
    def compare_runs(
        self,
        run1: Dict[str, Any],
        run2: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compare two evaluation runs."""
        score1 = run1.get("overall_score", 0)
        score2 = run2.get("overall_score", 0)
        
        diff = score2 - score1
        improvement = diff > 0
        
        return {
            "run1_score": score1,
            "run2_score": score2,
            "difference": diff,
            "improvement": improvement,
            "percent_change": (diff / score1 * 100) if score1 > 0 else 0,
            "better_run": "run2" if improvement else "run1",
        }
