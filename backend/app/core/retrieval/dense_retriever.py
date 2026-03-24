"""
Dense Retriever Module
Semantic search using vector embeddings
"""
from typing import List, Dict, Any, Optional
import numpy as np


class DenseRetriever:
    """
    Performs semantic search using dense vector embeddings
    """
    
    def __init__(self, vector_store=None, embedding_model=None):
        self.vector_store = vector_store
        self.embedding_model = embedding_model
    
    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        namespace: str = ""
    ) -> List[Dict[str, Any]]:
        """
        Retrieve documents by semantic similarity
        """
        if not self.embedding_model or not self.vector_store:
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.embed_query(query)
        
        # Search vector store
        results = self.vector_store.query_vectors(
            query_embedding=query_embedding.tolist(),
            top_k=top_k,
            filter_dict=filters,
            namespace=namespace,
            include_metadata=True
        )
        
        return results
    
    async def retrieve_with_scores(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve with additional scoring information
        """
        results = await self.retrieve(query, top_k=top_k)
        
        for result in results:
            result['retrieval_type'] = 'dense'
            result['score_type'] = 'cosine_similarity'
        
        return results
