"""
Hybrid Fusion Module
Combines dense and sparse retrieval using RRF
"""
from typing import List, Dict, Any


class HybridFusion:
    """
    Reciprocal Rank Fusion for combining retrieval results
    """
    
    def __init__(
        self,
        dense_weight: float = 0.7,
        sparse_weight: float = 0.3,
        k: int = 60
    ):
        self.dense_weight = dense_weight
        self.sparse_weight = sparse_weight
        self.k = k
    
    def fuse(
        self,
        dense_results: List[Dict[str, Any]],
        sparse_results: List[Dict[str, Any]],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Combine dense and sparse results using RRF
        """
        rrf_scores = {}
        doc_map = {}
        
        # Process dense results
        for i, result in enumerate(dense_results):
            doc_id = result['id']
            rrf_score = self.dense_weight / (self.k + i + 1)
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + rrf_score
            doc_map[doc_id] = result
        
        # Process sparse results
        for i, result in enumerate(sparse_results):
            doc_id = result['id']
            rrf_score = self.sparse_weight / (self.k + i + 1)
            rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + rrf_score
            doc_map[doc_id] = result
        
        # Sort by RRF score
        sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)
        
        # Build fused results
        fused_results = []
        for doc_id in sorted_ids[:top_k]:
            result = doc_map[doc_id].copy()
            result['rrf_score'] = rrf_scores[doc_id]
            result['fusion_method'] = 'rrf'
            fused_results.append(result)
        
        return fused_results
