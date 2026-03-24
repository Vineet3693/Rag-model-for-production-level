"""
Model Selector Module
Chooses appropriate LLM based on task complexity
"""
from typing import Dict, Any, Optional


class ModelSelector:
    """
    Selects the best model for each task
    """
    
    MODELS = {
        "fast": {"name": "llama3-8b-8192", "purpose": "Quick tasks, query rewriting"},
        "standard": {"name": "llama3-70b-8192", "purpose": "General RAG generation"},
        "reasoning": {"name": "mixtral-8x7b-32768", "purpose": "Complex reasoning"}
    }
    
    def __init__(self, default: str = "standard"):
        self.default = default
    
    def select_model(self, task_type: str, **kwargs) -> str:
        """Select model based on task type"""
        
        if task_type == "query_rewrite":
            return self.MODELS["fast"]["name"]
        elif task_type == "hyde":
            return self.MODELS["fast"]["name"]
        elif task_type == "generation":
            complexity = kwargs.get('complexity', 'medium')
            if complexity == "high":
                return self.MODELS["reasoning"]["name"]
            return self.MODELS["standard"]["name"]
        elif task_type == "evaluation":
            return self.MODELS["reasoning"]["name"]
        elif task_type == "summarization":
            return self.MODELS["standard"]["name"]
        else:
            return self.MODELS[self.default]["name"]
    
    def get_model_config(self, model_name: str) -> Dict[str, Any]:
        """Get configuration for a model"""
        for key, config in self.MODELS.items():
            if config["name"] == model_name:
                return {**config, "key": key}
        return {"name": model_name, "purpose": "unknown"}
