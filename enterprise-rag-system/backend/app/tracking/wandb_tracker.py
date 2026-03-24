"""Weights & Biases tracker for experiment monitoring and visualization."""
import logging
import os
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


class WandBTracker:
    """Track RAG experiments with Weights & Biases."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        project_name: Optional[str] = None,
        entity: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("WANDB_API_KEY")
        self.project_name = project_name or "enterprise-rag"
        self.entity = entity
        self.initialized = False
        self.run = None
        
        self._initialize()
    
    def _initialize(self):
        """Initialize W&B client."""
        if not self.api_key:
            logger.warning("W&B API key not provided. Tracking disabled.")
            return
        
        try:
            import wandb
            
            self.wandb = wandb
            self.initialized = True
            logger.info(f"W&B initialized for project: {self.project_name}")
        except ImportError:
            logger.warning("W&B not installed. Install with: pip install wandb")
        except Exception as e:
            logger.error(f"Failed to initialize W&B: {str(e)}")
    
    def start_run(
        self,
        run_name: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        resume: str = "allow",
    ) -> Optional[str]:
        """
        Start a new W&B run.
        
        Args:
            run_name: Name of the run
            config: Configuration dictionary
            tags: List of tags
            resume: Resume strategy ("allow", "must", "never")
        
        Returns:
            Run ID if successful
        """
        if not self.initialized:
            return None
        
        try:
            self.run = self.wandb.init(
                project=self.project_name,
                entity=self.entity,
                name=run_name,
                config=config or {},
                tags=tags or [],
                resume=resume,
            )
            
            logger.info(f"Started W&B run: {self.run.id}")
            return self.run.id
        except Exception as e:
            logger.error(f"Failed to start W&B run: {str(e)}")
            return None
    
    def log_config(self, config: Dict[str, Any]) -> bool:
        """
        Log configuration to the current run.
        
        Args:
            config: Configuration dictionary
        
        Returns:
            True if successful
        """
        if not self.initialized or not self.run:
            return False
        
        try:
            self.wandb.config.update(config)
            logger.info(f"Logged configuration with {len(config)} parameters")
            return True
        except Exception as e:
            logger.error(f"Failed to log config: {str(e)}")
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
        if not self.initialized or not self.run:
            return False
        
        try:
            self.wandb.log(metrics, step=step)
            logger.info(f"Logged {len(metrics)} metrics")
            return True
        except Exception as e:
            logger.error(f"Failed to log metrics: {str(e)}")
            return False
    
    def log_query_batch(
        self,
        queries: List[Dict[str, Any]],
        batch_name: str = "query_batch",
    ) -> bool:
        """
        Log a batch of query results as a table.
        
        Args:
            queries: List of query result dicts
            batch_name: Name for the batch
        
        Returns:
            True if successful
        """
        if not self.initialized or not self.run:
            return False
        
        try:
            # Create W&B Table
            columns = ["query", "answer", "context_count", "faithfulness", "relevancy"]
            table = self.wandb.Table(columns=columns)
            
            for q in queries:
                table.add_data(
                    q.get("query", ""),
                    q.get("answer", ""),
                    len(q.get("contexts", [])),
                    q.get("scores", {}).get("faithfulness", 0),
                    q.get("scores", {}).get("relevancy", 0),
                )
            
            self.wandb.log({batch_name: table})
            logger.info(f"Logged batch '{batch_name}' with {len(queries)} queries")
            return True
            
        except Exception as e:
            logger.error(f"Failed to log query batch: {str(e)}")
            return False
    
    def log_artifact(
        self,
        file_path: str,
        artifact_type: str = "dataset",
        name: Optional[str] = None,
    ) -> bool:
        """
        Log an artifact (file) to W&B.
        
        Args:
            file_path: Path to the file
            artifact_type: Type of artifact
            name: Artifact name
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            artifact = self.wandb.Artifact(name=name or f"{artifact_type}_{hash(file_path) % 10000}", type=artifact_type)
            artifact.add_file(file_path)
            self.wandb.log_artifact(artifact)
            
            logger.info(f"Logged artifact from {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to log artifact: {str(e)}")
            return False
    
    def finish(self) -> bool:
        """
        Finish the current run.
        
        Returns:
            True if successful
        """
        if not self.initialized:
            return False
        
        try:
            if self.run:
                self.wandb.finish()
                logger.info("W&B run finished")
            return True
        except Exception as e:
            logger.error(f"Failed to finish run: {str(e)}")
            return False
    
    def get_run_history(
        self,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get history of runs from W&B.
        
        Args:
            filters: Optional filters
        
        Returns:
            List of run summaries
        """
        if not self.initialized:
            return []
        
        try:
            api = self.wandb.Api()
            runs = api.runs(f"{self.entity}/{self.project_name}" if self.entity else self.project_name)
            
            results = []
            for run in runs:
                if filters:
                    # Apply filters
                    match = True
                    for key, value in filters.items():
                        if getattr(run, key, None) != value:
                            match = False
                            break
                    if not match:
                        continue
                
                results.append({
                    "id": run.id,
                    "name": run.name,
                    "state": run.state,
                    "created_at": run.created_at,
                    "metrics": run.summary,
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to get run history: {str(e)}")
            return []
