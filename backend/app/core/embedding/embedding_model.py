"""
Embedding Model Module
Loads and manages embedding models for vector generation
"""
from typing import List, Dict, Any, Optional, Union
import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingModel:
    """
    Manages embedding model loading and inference
    """
    
    def __init__(
        self,
        model_name: str = "BAAI/bge-large-en-v1.5",
        device: str = None,
        cache_dir: str = None
    ):
        self.model_name = model_name
        self.device = device or ("cuda" if self._is_cuda_available() else "cpu")
        self.cache_dir = cache_dir
        self._model = None
    
    def _is_cuda_available(self) -> bool:
        """Check if CUDA is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False
    
    def load_model(self):
        """Load the embedding model"""
        if self._model is None:
            self._model = SentenceTransformer(
                self.model_name,
                device=self.device,
                cache_folder=self.cache_dir
            )
        return self._model
    
    def embed(
        self,
        texts: Union[str, List[str]],
        batch_size: int = 32,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Generate embeddings for text(s)
        """
        model = self.load_model()
        
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=normalize
        )
        
        return embeddings
    
    def embed_query(
        self,
        query: str,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Generate embedding for a query
        """
        # Some models benefit from query prefix
        if "bge" in self.model_name.lower():
            query = f"Represent this sentence for searching relevant passages: {query}"
        
        return self.embed(query, normalize=normalize)[0]
    
    def embed_documents(
        self,
        documents: List[str],
        batch_size: int = 32,
        normalize: bool = True
    ) -> np.ndarray:
        """
        Generate embeddings for multiple documents
        """
        return self.embed(documents, batch_size=batch_size, normalize=normalize)
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings"""
        model = self.load_model()
        return model.get_sentence_embedding_dimension()
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "embedding_dimension": self.get_embedding_dimension(),
            "cache_dir": self.cache_dir,
        }


class MultiEmbeddingModel:
    """
    Manages multiple embedding models for different use cases
    """
    
    def __init__(self):
        self._models: Dict[str, EmbeddingModel] = {}
    
    def register_model(
        self,
        name: str,
        model_name: str,
        purpose: str = "general"
    ):
        """Register an embedding model"""
        self._models[name] = EmbeddingModel(model_name=model_name)
        self._models[name].purpose = purpose
    
    def get_model(self, name: str) -> Optional[EmbeddingModel]:
        """Get a registered model by name"""
        return self._models.get(name)
    
    def embed_with_model(
        self,
        name: str,
        texts: Union[str, List[str]]
    ) -> Optional[np.ndarray]:
        """Embed texts using a specific model"""
        model = self.get_model(name)
        if model is None:
            return None
        return model.embed(texts)
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List all registered models"""
        return [
            {
                "name": name,
                "model_name": model.model_name,
                "purpose": getattr(model, 'purpose', 'unknown'),
                "dimension": model.get_embedding_dimension(),
            }
            for name, model in self._models.items()
        ]


# Default embedding configuration
DEFAULT_EMBEDDING_CONFIG = {
    "model_name": "BAAI/bge-large-en-v1.5",
    "dimension": 1024,
    "max_input_length": 512,
}
