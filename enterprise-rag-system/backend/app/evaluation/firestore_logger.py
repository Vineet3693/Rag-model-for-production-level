"""Firestore logger for saving evaluation scores to Firebase."""
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class FirestoreLogger:
    """Log evaluation scores and metrics to Firestore."""
    
    def __init__(self, firestore_client=None):
        self.firestore_client = firestore_client
        self.collection_name = "evaluations"
    
    def log_evaluation(
        self,
        evaluation_data: Dict[str, Any],
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> str:
        """
        Log evaluation results to Firestore.
        
        Args:
            evaluation_data: Dictionary containing evaluation metrics
            user_id: Optional user ID for filtering
            session_id: Optional session ID for tracking
        
        Returns:
            Document ID of the logged evaluation
        """
        if not self.firestore_client:
            logger.warning("Firestore client not initialized, skipping log")
            return ""
        
        try:
            # Prepare document
            doc_data = {
                "timestamp": datetime.utcnow(),
                "user_id": user_id or "anonymous",
                "session_id": session_id or "",
                "overall_score": evaluation_data.get("overall_score", 0),
                "quality_tier": evaluation_data.get("quality_tier", "UNKNOWN"),
                "framework_scores": evaluation_data.get("framework_scores", {}),
                "metrics_breakdown": evaluation_data.get("metrics_breakdown", {}),
                "weights_used": evaluation_data.get("weights_used", {}),
                "metadata": {
                    "source": "rag_evaluation",
                    "version": "1.0.0",
                },
            }
            
            # Add to Firestore
            db = self.firestore_client
            collection_ref = db.collection(self.collection_name)
            doc_ref = collection_ref.add(doc_data)
            
            doc_id = doc_ref[1].id
            logger.info(f"Evaluation logged to Firestore with ID: {doc_id}")
            
            return doc_id
            
        except Exception as e:
            logger.error(f"Failed to log evaluation to Firestore: {str(e)}")
            return ""
    
    def log_query_evaluation(
        self,
        query: str,
        answer: str,
        contexts: list,
        scores: Dict[str, float],
        user_id: Optional[str] = None,
    ) -> str:
        """
        Log individual query evaluation to Firestore.
        
        Args:
            query: User's question
            answer: Generated answer
            contexts: Retrieved contexts
            scores: Evaluation scores
            user_id: Optional user ID
        
        Returns:
            Document ID
        """
        if not self.firestore_client:
            return ""
        
        try:
            doc_data = {
                "timestamp": datetime.utcnow(),
                "user_id": user_id or "anonymous",
                "query": query,
                "answer": answer,
                "context_count": len(contexts),
                "scores": scores,
                "type": "query_level",
            }
            
            collection_ref = self.firestore_client.collection("query_evaluations")
            doc_ref = collection_ref.add(doc_data)
            
            logger.info(f"Query evaluation logged with ID: {doc_ref[1].id}")
            return doc_ref[1].id
            
        except Exception as e:
            logger.error(f"Failed to log query evaluation: {str(e)}")
            return ""
    
    def get_evaluation_history(
        self,
        user_id: Optional[str] = None,
        limit: int = 100,
        start_time: Optional[datetime] = None,
    ) -> list:
        """
        Retrieve evaluation history from Firestore.
        
        Args:
            user_id: Filter by user ID
            limit: Maximum number of records to retrieve
            start_time: Filter evaluations after this time
        
        Returns:
            List of evaluation documents
        """
        if not self.firestore_client:
            return []
        
        try:
            collection_ref = self.firestore_client.collection(self.collection_name)
            query = collection_ref.order_by("timestamp", direction="DESCENDING").limit(limit)
            
            if user_id:
                query = query.where("user_id", "==", user_id)
            
            if start_time:
                query = query.where("timestamp", ">=", start_time)
            
            docs = query.stream()
            results = []
            
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                results.append(data)
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to retrieve evaluation history: {str(e)}")
            return []
    
    def get_aggregate_stats(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Get aggregate statistics from evaluation history.
        
        Args:
            start_time: Start of time range
            end_time: End of time range
        
        Returns:
            Dictionary with aggregate statistics
        """
        if not self.firestore_client:
            return {"error": "Firestore not available"}
        
        try:
            evaluations = self.get_evaluation_history(
                limit=1000,
                start_time=start_time,
            )
            
            if not evaluations:
                return {"error": "No evaluations found"}
            
            overall_scores = [e.get("overall_score", 0) for e in evaluations]
            
            stats = {
                "total_evaluations": len(evaluations),
                "avg_overall_score": sum(overall_scores) / len(overall_scores),
                "min_score": min(overall_scores),
                "max_score": max(overall_scores),
                "quality_distribution": self._calculate_quality_distribution(evaluations),
                "time_range": {
                    "start": start_time.isoformat() if start_time else None,
                    "end": end_time.isoformat() if end_time else None,
                },
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to calculate aggregate stats: {str(e)}")
            return {"error": str(e)}
    
    def _calculate_quality_distribution(self, evaluations: list) -> Dict[str, int]:
        """Calculate distribution of quality tiers."""
        distribution = {
            "EXCELLENT": 0,
            "GOOD": 0,
            "ACCEPTABLE": 0,
            "NEEDS_IMPROVEMENT": 0,
            "POOR": 0,
        }
        
        for eval_data in evaluations:
            tier = eval_data.get("quality_tier", "UNKNOWN")
            if tier in distribution:
                distribution[tier] += 1
        
        return distribution
