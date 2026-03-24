"""MLflow tracker for experiment logging and model tracking."""
import logging
import os
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


class MLflowTracker:
    """Track RAG experiments with MLflow."""
    
    def __init__(
        self,
        tracking_uri: Optional[str] = None,
        experiment_name: Optional[str] = None,
    ):
        self.tracking_uri = tracking_uri or os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
        self.experiment_name = experiment_name or os.getenv("MLFLOW_EXPERIMENT_NAME", "rag-experiments")
        self.initialized = False
        self.experiment_id = None
        
        self._initialize()
    
    def _initialize(self):
        """Initialize MLflow client and experiment."""
        try:
            import mlflow
            
            self.mlflow = mlflow
            self.mlflow.set_tracking_uri(self.tracking_uri)
            
            # Get or create experiment
            experiment = self.mlflow.get_experiment_by_name(self.experiment_name)
            if experiment:
                self.experiment_id = experiment.experiment_id
            else:
                self.experiment_id = self.mlflow.create_experiment(self.experiment_name)
            
            self.mlflow.set_experiment(self.experiment_name)
            self.initialized = True
            
            logger.info(f"MLflow initialized for experiment: {self.experiment_name}")
        except ImportError:
            logger.warning("MLflow not installed. Install with: pip install mlflow")
        except Exception as e:
            logger.error(f"Failed to initialize MLflow: {str(e)}")
    
    def start_run(
        self,
        run_name: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
    ) -> Optional[str]:
        """
        Start a new MLflow run.
        
        Args:
            run_name: Name of the run
            tags: Optional tags
        
        Returns:
            Run ID if successful
        """
        if not self.initialized:
            return None
        
        try:
            run = self.mlflow.start_run(run_name=run_name, tags=tags or {})
            logger.info(f"Started MLflow run: {run.info.run_id}")
            return run.info.run_id
        except Exception as e:
            logger.error(f"Failed to start run: {str(e)}")
            return None
    
    def log_params(self, params: Dict[str, Any]) -> bool:
        """
        Log parameters to the current run.
        
        Args:
            params: Dictionary of parameters
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            for key, value in params.items():
                self.mlflow.log_param(key, value)
            
            logger.info(f"Logged {len(params)} parameters")
            return True
        except Exception as e:
            logger.error(f"Failed to log parameters: {str(e)}")
            return False
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None) -> bool:
        """
        Log metrics to the current run.
        
        Args:
            metrics: Dictionary of metrics
            step: Optional step number
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            for key, value in metrics.items():
                if step is not None:
                    self.mlflow.log_metric(key, value, step=step)
                else:
                    self.mlflow.log_metric(key, value)
            
            logger.info(f"Logged {len(metrics)} metrics")
            return True
        except Exception as e:
            logger.error(f"Failed to log metrics: {str(e)}")
            return False
    
    def log_query_experiment(
        self,
        query: str,
        answer: str,
        contexts: List[str],
        retrieval_config: Dict[str, Any],
        evaluation_scores: Dict[str, float],
        user_id: Optional[str] = None,
    ) -> Optional[str]:
        """
        Log a complete query experiment.
        
        Args:
            query: User's question
            answer: Generated answer
            contexts: Retrieved contexts
            retrieval_config: Retrieval configuration
            evaluation_scores: Evaluation scores
            user_id: Optional user ID
        
        Returns:
            Run ID
        """
        run_id = self.start_run(
            run_name=f"query_{hash(query) % 10000}",
            tags={"type": "query", "user_id": user_id or "anonymous"},
        )
        
        if not run_id:
            return None
        
        try:
            # Log parameters
            params = {
                "query_length": len(query),
                "context_count": len(contexts),
                **retrieval_config,
            }
            self.log_params(params)
            
            # Log metrics
            self.log_metrics(evaluation_scores)
            
            # Log artifacts (text files)
            self.mlflow.log_text(query, "input/query.txt")
            self.mlflow.log_text(answer, "output/answer.txt")
            
            logger.info(f"Logged query experiment with run ID: {run_id}")
            return run_id
            
        except Exception as e:
            logger.error(f"Failed to log query experiment: {str(e)}")
            return None
    
    def end_run(self, status: str = "FINISHED") -> bool:
        """
        End the current run.
        
        Args:
            status: Run status (FINISHED, FAILED, etc.)
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            self.mlflow.end_run(status=status)
            logger.info(f"Ended run with status: {status}")
            return True
        except Exception as e:
            logger.error(f"Failed to end run: {str(e)}")
            return False
    
    def compare_experiments(
        self,
        experiment_ids: Optional[List[str]] = None,
        metric_keys: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Compare multiple experiments.
        
        Args:
            experiment_ids: List of experiment IDs to compare
            metric_keys: Metric keys to compare
        
        Returns:
            Comparison results
        """
        if not self.initialized:
            return {"error": "MLflow not initialized"}
        
        try:
            runs = self.mlflow.search_runs(
                experiment_ids=[self.experiment_id],
                order_by=["start_time DESC"],
            )
            
            if runs.empty:
                return {"error": "No runs found"}
            
            # Calculate averages for specified metrics
            metric_keys = metric_keys or ["faithfulness", "answer_relevancy"]
            results = {}
            
            for metric in metric_keys:
                if metric in runs.columns:
                    results[metric] = {
                        "mean": runs[metric].mean(),
                        "std": runs[metric].std(),
                        "min": runs[metric].min(),
                        "max": runs[metric].max(),
                    }
            
            results["total_runs"] = len(runs)
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to compare experiments: {str(e)}")
            return {"error": str(e)}
