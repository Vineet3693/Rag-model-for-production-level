"""
Sparse Retriever Module
Keyword-based search using BM25
"""
from typing import List, Dict, Any, Optional


class SparseRetriever:
    """
    Performs keyword search using BM25 algorithm
    """
    
    def __init__(self, keyword_index=None):
        self.keyword_index = keyword_index
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve documents by keyword matching
        """
        if not self.keyword_index:
            return []
        
        results = self.keyword_index.search(
            query=query,
            top_k=top_k,
            filter_metadata=filters
        )
        
        for result in results:
            result['retrieval_type'] = 'sparse'
            result['score_type'] = 'bm25'
        
        return results
    
    def add_documents(
        self,
        documents: List[Dict[str, Any]]
    ):
        """Add documents to the index"""
        for doc in documents:
            self.keyword_index.add_chunk(
                chunk_id=doc['id'],
                content=doc['content'],
                metadata=doc.get('metadata', {})
            )
