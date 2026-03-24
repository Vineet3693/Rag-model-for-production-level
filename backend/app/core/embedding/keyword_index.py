"""
Keyword Index Module
BM25 implementation for sparse retrieval
"""
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict
import math
import re


class BM25Index:
    """
    BM25 keyword search index for sparse retrieval
    """
    
    def __init__(
        self,
        k1: float = 1.5,
        b: float = 0.75
    ):
        self.k1 = k1  # Term frequency saturation parameter
        self.b = b    # Length normalization parameter
        self.documents: Dict[str, str] = {}
        self.doc_lengths: Dict[str, int] = {}
        self.avg_doc_length: float = 0.0
        self.term_freq: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.doc_freq: Dict[str, int] = defaultdict(int)
        self.total_docs: int = 0
    
    def tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        text = text.lower()
        tokens = re.findall(r'\b\w+\b', text)
        return [t for t in tokens if len(t) > 2]
    
    def add_document(
        self,
        doc_id: str,
        content: str
    ):
        """Add a document to the index"""
        tokens = self.tokenize(content)
        
        self.documents[doc_id] = content
        self.doc_lengths[doc_id] = len(tokens)
        
        # Update term frequencies
        for token in set(tokens):
            self.term_freq[token][doc_id] += 1
            self.doc_freq[token] += 1
        
        # Update statistics
        self.total_docs = len(self.documents)
        total_length = sum(self.doc_lengths.values())
        self.avg_doc_length = total_length / self.total_docs if self.total_docs > 0 else 0
    
    def remove_document(self, doc_id: str):
        """Remove a document from the index"""
        if doc_id not in self.documents:
            return
        
        content = self.documents[doc_id]
        tokens = self.tokenize(content)
        
        # Update term frequencies
        for token in set(tokens):
            if doc_id in self.term_freq[token]:
                del self.term_freq[token][doc_id]
                self.doc_freq[token] -= 1
                if self.doc_freq[token] <= 0:
                    del self.doc_freq[token]
        
        del self.documents[doc_id]
        del self.doc_lengths[doc_id]
        
        # Update statistics
        self.total_docs = len(self.documents)
        if self.total_docs > 0:
            total_length = sum(self.doc_lengths.values())
            self.avg_doc_length = total_length / self.total_docs
    
    def bm25_score(
        self,
        token: str,
        doc_id: str
    ) -> float:
        """Calculate BM25 score for a token in a document"""
        if token not in self.doc_freq:
            return 0.0
        
        tf = self.term_freq[token][doc_id]
        df = self.doc_freq[token]
        doc_len = self.doc_lengths[doc_id]
        
        # IDF component
        idf = math.log((self.total_docs - df + 0.5) / (df + 0.5) + 1)
        
        # TF component with saturation
        tf_num = tf * (self.k1 + 1)
        tf_den = tf + self.k1 * (1 - self.b + self.b * doc_len / self.avg_doc_length)
        
        return idf * (tf_num / tf_den) if tf_den > 0 else 0.0
    
    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """Search for documents matching the query"""
        query_tokens = self.tokenize(query)
        
        scores = defaultdict(float)
        
        for token in query_tokens:
            if token in self.doc_freq:
                for doc_id in self.term_freq[token]:
                    scores[doc_id] += self.bm25_score(token, doc_id)
        
        # Sort by score
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_results[:top_k]
    
    def batch_add_documents(
        self,
        documents: List[Tuple[str, str]]
    ):
        """Add multiple documents at once"""
        for doc_id, content in documents:
            self.add_document(doc_id, content)
    
    def get_index_stats(self) -> Dict[str, Any]:
        """Get index statistics"""
        return {
            "total_documents": self.total_docs,
            "unique_terms": len(self.doc_freq),
            "avg_doc_length": self.avg_doc_length,
            "k1": self.k1,
            "b": self.b,
        }


class KeywordIndex:
    """
    Wrapper for keyword indexing with additional features
    """
    
    def __init__(self):
        self.index = BM25Index()
        self.metadata: Dict[str, Dict[str, Any]] = {}
    
    def add_chunk(
        self,
        chunk_id: str,
        content: str,
        metadata: Dict[str, Any]
    ):
        """Add a chunk to the index"""
        self.index.add_document(chunk_id, content)
        self.metadata[chunk_id] = metadata
    
    def remove_chunk(self, chunk_id: str):
        """Remove a chunk from the index"""
        self.index.remove_document(chunk_id)
        if chunk_id in self.metadata:
            del self.metadata[chunk_id]
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search chunks with optional metadata filtering"""
        results = self.index.search(query, top_k * 2)  # Get more for filtering
        
        filtered_results = []
        for chunk_id, score in results:
            meta = self.metadata.get(chunk_id, {})
            
            # Apply filters
            if filter_metadata:
                match = True
                for key, value in filter_metadata.items():
                    if meta.get(key) != value:
                        match = False
                        break
                if not match:
                    continue
            
            filtered_results.append({
                "id": chunk_id,
                "score": score,
                "metadata": meta
            })
        
        return filtered_results[:top_k]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics"""
        return {
            **self.index.get_index_stats(),
            "indexed_chunks": len(self.metadata)
        }
