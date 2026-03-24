"""
Reranker Module
Reranks retrieved documents for better relevance
"""
from typing import List, Dict, Any, Optional
import os


class Reranker:
    """
    Reranks retrieved documents using Cohere or cross-encoder
    """
    
    def __init__(self, api_key: str = None, model: str = "rerank-english-v3.0"):
        self.api_key = api_key or os.getenv("COHERE_API_KEY")
        self.model = model
        self._client = None
    
    def _get_client(self):
        if self._client is None:
            try:
                import cohere
                self._client = cohere.Client(self.api_key)
            except ImportError:
                raise ImportError("Cohere not installed. Run: pip install cohere")
        return self._client
    
    async def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Rerank documents based on relevance to query
        """
        if not documents:
            return []
        
        try:
            client = self._get_client()
            
            texts = [doc.get('content', '') for doc in documents]
            
            response = client.rerank(
                query=query,
                documents=texts,
                top_n=top_n,
                model=self.model
            )
            
            reranked = []
            for result in response.results:
                original_idx = result.index
                doc = documents[original_idx].copy()
                doc['rerank_score'] = result.relevance_score
                doc['rerank_position'] = len(reranked)
                reranked.append(doc)
            
            return reranked
            
        except Exception as e:
            print(f"Error reranking: {e}")
            return documents[:top_n]
    
    def rerank_by_similarity(
        self,
        query_embedding: Any,
        documents: List[Dict[str, Any]],
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Simple reranking by cosine similarity
        """
        import numpy as np
        
        scored_docs = []
        for doc in documents:
            doc_embedding = np.array(doc.get('embedding', []))
            if len(doc_embedding) > 0:
                similarity = np.dot(query_embedding, doc_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding)
                )
                doc_copy = doc.copy()
                doc_copy['similarity_score'] = float(similarity)
                scored_docs.append(doc_copy)
        
        scored_docs.sort(key=lambda x: x['similarity_score'], reverse=True)
        return scored_docs[:top_n]
