"""
Vector Store Module
Handles vector database operations with Pinecone
"""
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import os


class VectorStore:
    """
    Manages vector storage and retrieval with Pinecone
    """
    
    def __init__(
        self,
        api_key: str = None,
        environment: str = None,
        index_name: str = None
    ):
        self.api_key = api_key or os.getenv("PINECONE_API_KEY")
        self.environment = environment or os.getenv("PINECONE_ENV", "us-east-1")
        self.index_name = index_name or os.getenv("PINECONE_INDEX_NAME", "rag-enterprise")
        self._index = None
        self._pinecone = None
    
    def _initialize(self):
        """Initialize Pinecone connection"""
        if self._index is None:
            try:
                import pinecone
                pinecone.init(api_key=self.api_key, environment=self.environment)
                self._pinecone = pinecone
                self._index = pinecone.Index(self.index_name)
            except ImportError:
                raise ImportError("Pinecone not installed. Run: pip install pinecone-client")
            except Exception as e:
                raise Exception(f"Failed to initialize Pinecone: {str(e)}")
        return self._index
    
    def upsert_vectors(
        self,
        vectors: List[Tuple[str, List[float], Dict[str, Any]]],
        namespace: str = ""
    ) -> Dict[str, Any]:
        """
        Upsert vectors into the index
        vectors: List of (id, embedding, metadata) tuples
        """
        index = self._initialize()
        
        try:
            response = index.upsert(
                vectors=vectors,
                namespace=namespace
            )
            return {
                "success": True,
                "upserted_count": len(vectors),
                "response": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def query_vectors(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None,
        namespace: str = "",
        include_metadata: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Query vectors by similarity
        """
        index = self._initialize()
        
        try:
            response = index.query(
                vector=query_embedding,
                top_k=top_k,
                filter=filter_dict,
                namespace=namespace,
                include_metadata=include_metadata
            )
            
            results = []
            for match in response.get('matches', []):
                results.append({
                    "id": match['id'],
                    "score": match['score'],
                    "metadata": match.get('metadata', {}),
                    "values": match.get('values', [])
                })
            
            return results
            
        except Exception as e:
            return []
    
    def delete_vectors(
        self,
        ids: Optional[List[str]] = None,
        filter_dict: Optional[Dict[str, Any]] = None,
        namespace: str = ""
    ) -> Dict[str, Any]:
        """
        Delete vectors from the index
        """
        index = self._initialize()
        
        try:
            if ids:
                index.delete(ids=ids, namespace=namespace)
            elif filter_dict:
                index.delete(filter=filter_dict, namespace=namespace)
            
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_index_stats(self, namespace: str = "") -> Dict[str, Any]:
        """
        Get index statistics
        """
        index = self._initialize()
        
        try:
            stats = index.describe_index_stats(filter=namespace if namespace else None)
            return {
                "success": True,
                "stats": stats
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_namespaces(self) -> List[str]:
        """
        List all namespaces in the index
        """
        index = self._initialize()
        
        try:
            stats = index.describe_index_stats()
            namespaces = list(stats.get('namespaces', {}).keys())
            return namespaces
        except Exception:
            return []
    
    def create_index(
        self,
        dimension: int = 1024,
        metric: str = "cosine"
    ) -> Dict[str, Any]:
        """
        Create a new Pinecone index
        """
        try:
            import pinecone
            pinecone.init(api_key=self.api_key, environment=self.environment)
            
            existing_indexes = pinecone.list_indexes()
            if self.index_name not in existing_indexes:
                pinecone.create_index(
                    name=self.index_name,
                    dimension=dimension,
                    metric=metric
                )
                return {"success": True, "message": f"Index {self.index_name} created"}
            else:
                return {"success": True, "message": f"Index {self.index_name} already exists"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def delete_index(self) -> Dict[str, Any]:
        """
        Delete the Pinecone index
        """
        try:
            import pinecone
            pinecone.init(api_key=self.api_key, environment=self.environment)
            pinecone.delete_index(self.index_name)
            return {"success": True, "message": f"Index {self.index_name} deleted"}
        except Exception as e:
            return {"success": False, "error": str(e)}


class HybridVectorStore(VectorStore):
    """
    Extended vector store supporting hybrid search
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dense_weight = kwargs.get('dense_weight', 0.7)
        self.sparse_weight = kwargs.get('sparse_weight', 0.3)
    
    def hybrid_query(
        self,
        dense_results: List[Dict[str, Any]],
        sparse_results: List[Dict[str, Any]],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Combine dense and sparse retrieval results using RRF
        """
        # Reciprocal Rank Fusion
        rrf_scores = {}
        
        for i, result in enumerate(dense_results):
            doc_id = result['id']
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + (self.dense_weight / (i + 1))
        
        for i, result in enumerate(sparse_results):
            doc_id = result['id']
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + (self.sparse_weight / (i + 1))
        
        # Sort by RRF score
        sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)
        
        # Create result map
        result_map = {r['id']: r for r in dense_results + sparse_results}
        
        # Return top-k fused results
        fused_results = []
        for doc_id in sorted_ids[:top_k]:
            if doc_id in result_map:
                result = result_map[doc_id].copy()
                result['rrf_score'] = rrf_scores[doc_id]
                fused_results.append(result)
        
        return fused_results
