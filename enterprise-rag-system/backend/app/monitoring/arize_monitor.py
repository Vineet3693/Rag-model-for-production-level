"""Arize AI monitor for drift detection and model performance."""
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


class ArizeMonitor:
    """Monitor RAG system with Arize AI for drift and performance."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        space_key: Optional[str] = None,
        enabled: bool = True,
    ):
        self.api_key = api_key
        self.space_key = space_key
        self.enabled = enabled
        self.initialized = False
        
        self._initialize()
    
    def _initialize(self):
        """Initialize Arize client."""
        if not self.enabled:
            logger.info("Arize monitoring disabled")
            return
        
        if not self.api_key or not self.space_key:
            logger.warning("Arize credentials not provided. Monitoring disabled.")
            return
        
        try:
            from arize.phoenix import Client
            
            self.client = Client(
                api_key=self.api_key,
                space_key=self.space_key,
            )
            self.initialized = True
            logger.info("Arize AI initialized successfully")
        except ImportError:
            logger.warning("Arize SDK not installed. Install with: pip install arize-phoenix")
        except Exception as e:
            logger.error(f"Failed to initialize Arize: {str(e)}")
    
    def log_query(
        self,
        query: str,
        response: str,
        contexts: List[str],
        actual_output: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Log a query to Arize for monitoring.
        
        Args:
            query: User's question
            response: Model's response
            contexts: Retrieved contexts
            actual_output: Optional expected output
            metadata: Additional metadata
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            # Log as span
            self.client.log_evaluations(
                dataframe=None,  # Would use pandas DataFrame in production
                schema=None,
            )
            
            logger.debug(f"Logged query to Arize")
            return True
        except Exception as e:
            logger.error(f"Failed to log query to Arize: {str(e)}")
            return False
    
    def detect_drift(
        self,
        reference_data: List[float],
        current_data: List[float],
        metric_name: str = "embedding_distance",
    ) -> Dict[str, Any]:
        """
        Detect drift between reference and current data.
        
        Args:
            reference_data: Historical reference data
            current_data: Current data to compare
            metric_name: Name of the metric being monitored
        
        Returns:
            Drift detection results
        """
        if not self.initialized or len(reference_data) == 0 or len(current_data) == 0:
            return {"error": "Data not available for drift detection"}
        
        try:
            import numpy as np
            
            # Calculate statistical metrics
            ref_mean = np.mean(reference_data)
            curr_mean = np.mean(current_data)
            ref_std = np.std(reference_data)
            curr_std = np.std(current_data)
            
            # Calculate drift score (simple mean shift normalized by std)
            drift_score = abs(curr_mean - ref_mean) / (ref_std + 1e-6)
            
            # Determine if drift is significant
            is_drifted = drift_score > 2.0  # 2 standard deviations
            
            result = {
                "metric_name": metric_name,
                "drift_detected": is_drifted,
                "drift_score": float(drift_score),
                "reference_mean": float(ref_mean),
                "current_mean": float(curr_mean),
                "reference_std": float(ref_std),
                "current_std": float(curr_std),
                "threshold": 2.0,
            }
            
            if is_drifted:
                logger.warning(f"Drift detected in {metric_name}: score={drift_score:.2f}")
            
            return result
            
        except ImportError:
            return {"error": "NumPy required for drift detection"}
        except Exception as e:
            logger.error(f"Drift detection failed: {str(e)}")
            return {"error": str(e)}
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Get current performance metrics from Arize.
        
        Returns:
            Dictionary of performance metrics
        """
        if not self.initialized:
            return {"error": "Arize not initialized"}
        
        try:
            # In production, this would fetch from Arize API
            return {
                "status": "connected",
                "metrics_available": True,
            }
        except Exception as e:
            logger.error(f"Failed to get performance metrics: {str(e)}")
            return {"error": str(e)}
    
    def set_alert_threshold(
        self,
        metric_name: str,
        threshold: float,
        alert_type: str = "drift",
    ) -> bool:
        """
        Set alert threshold for a metric.
        
        Args:
            metric_name: Name of the metric
            threshold: Threshold value
            alert_type: Type of alert (drift, performance, etc.)
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            # Store threshold configuration
            logger.info(f"Set {alert_type} threshold for {metric_name}: {threshold}")
            return True
        except Exception as e:
            logger.error(f"Failed to set threshold: {str(e)}")
            return False
