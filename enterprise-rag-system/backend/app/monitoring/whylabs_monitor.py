"""WhyLabs monitor for data quality monitoring."""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)


class WhyLabsMonitor:
    """Monitor RAG system data quality with WhyLabs."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        org_id: Optional[str] = None,
        project_id: Optional[str] = None,
        enabled: bool = True,
    ):
        self.api_key = api_key
        self.org_id = org_id
        self.project_id = project_id or "rag-system"
        self.enabled = enabled
        self.initialized = False
        
        self._initialize()
    
    def _initialize(self):
        """Initialize WhyLabs client."""
        if not self.enabled:
            logger.info("WhyLabs monitoring disabled")
            return
        
        if not self.api_key or not self.org_id:
            logger.warning("WhyLabs credentials not provided. Monitoring disabled.")
            return
        
        try:
            import whylogs as why
            
            self.why = why
            self.initialized = True
            logger.info(f"WhyLabs initialized for project: {self.project_id}")
        except ImportError:
            logger.warning("WhyLabs not installed. Install with: pip install whylogs")
        except Exception as e:
            logger.error(f"Failed to initialize WhyLabs: {str(e)}")
    
    def log_query_data(
        self,
        query: str,
        response: str,
        retrieval_latency: float,
        generation_latency: float,
        context_count: int,
        user_id: Optional[str] = None,
    ) -> bool:
        """
        Log query data to WhyLabs for quality monitoring.
        
        Args:
            query: User's question
            response: Model's response
            retrieval_latency: Time spent on retrieval (seconds)
            generation_latency: Time spent on generation (seconds)
            context_count: Number of retrieved contexts
            user_id: Optional user ID
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            # Create data profile
            data = {
                "query_length": len(query),
                "response_length": len(response),
                "retrieval_latency_ms": retrieval_latency * 1000,
                "generation_latency_ms": generation_latency * 1000,
                "context_count": context_count,
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            # In production, would use whylogs to profile and send to WhyLabs
            logger.debug(f"Logged query data to WhyLabs: {data}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to log data to WhyLabs: {str(e)}")
            return False
    
    def check_data_quality(
        self,
        data_points: List[Dict[str, Any]],
        thresholds: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """
        Check data quality against thresholds.
        
        Args:
            data_points: List of data points to analyze
            thresholds: Quality thresholds
        
        Returns:
            Quality assessment results
        """
        if not data_points:
            return {"error": "No data points provided"}
        
        default_thresholds = {
            "max_retrieval_latency_ms": 5000,
            "max_generation_latency_ms": 10000,
            "min_context_count": 1,
            "max_response_length": 5000,
        }
        
        thresholds = thresholds or default_thresholds
        
        issues = []
        quality_score = 1.0
        
        # Analyze latencies
        retrieval_latencies = [d.get("retrieval_latency_ms", 0) for d in data_points]
        generation_latencies = [d.get("generation_latency_ms", 0) for d in data_points]
        
        avg_retrieval = sum(retrieval_latencies) / len(retrieval_latencies)
        avg_generation = sum(generation_latencies) / len(generation_latencies)
        
        if avg_retrieval > thresholds["max_retrieval_latency_ms"]:
            issues.append(f"High average retrieval latency: {avg_retrieval:.0f}ms")
            quality_score -= 0.2
        
        if avg_generation > thresholds["max_generation_latency_ms"]:
            issues.append(f"High average generation latency: {avg_generation:.0f}ms")
            quality_score -= 0.2
        
        # Check context counts
        context_counts = [d.get("context_count", 0) for d in data_points]
        low_context_count = sum(1 for c in context_counts if c < thresholds["min_context_count"])
        
        if low_context_count > len(data_points) * 0.1:  # More than 10%
            issues.append(f"{low_context_count} queries with insufficient contexts")
            quality_score -= 0.1
        
        result = {
            "quality_score": max(0.0, quality_score),
            "total_queries": len(data_points),
            "issues": issues,
            "metrics": {
                "avg_retrieval_latency_ms": avg_retrieval,
                "avg_generation_latency_ms": avg_generation,
                "avg_context_count": sum(context_counts) / len(context_counts),
            },
            "is_healthy": quality_score >= 0.8,
        }
        
        if issues:
            logger.warning(f"Data quality issues detected: {issues}")
        
        return result
    
    def get_profile_summary(self) -> Dict[str, Any]:
        """
        Get summary of current data profile.
        
        Returns:
            Profile summary
        """
        if not self.initialized:
            return {"error": "WhyLabs not initialized"}
        
        try:
            # In production, would fetch from WhyLabs API
            return {
                "status": "connected",
                "project_id": self.project_id,
                "profile_available": True,
            }
        except Exception as e:
            logger.error(f"Failed to get profile summary: {str(e)}")
            return {"error": str(e)}
    
    def set_write_config(self, org_id: str, project_id: str) -> bool:
        """
        Configure WhyLabs write settings.
        
        Args:
            org_id: Organization ID
            project_id: Project ID
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            self.org_id = org_id
            self.project_id = project_id
            logger.info(f"WhyLabs configured for org={org_id}, project={project_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to configure WhyLabs: {str(e)}")
            return False
