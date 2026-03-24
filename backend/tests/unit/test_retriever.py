"""Unit tests for the retriever module."""
import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.app.core.retrieval.dense_retriever import DenseRetriever
from backend.app.core.retrieval.sparse_retriever import SparseRetriever
from backend.app.core.retrieval.hybrid_fusion import HybridFusion, reciprocal_rank_fusion


class TestDenseRetriever:
    """Test cases for DenseRetriever class."""

    @pytest.fixture
    def mock_pinecone_index(self):
        """Mock Pinecone index."""
        mock_index = MagicMock()
        mock_index.query = AsyncMock(
            return_value={
                "matches": [
                    {"id": "doc1", "score": 0.95, "metadata": {"text": "Relevant content 1"}},
                    {"id": "doc2", "score": 0.87, "metadata": {"text": "Relevant content 2"}}
                ]
            }
        )
        return mock_index

    def test_retrieve_documents(self, mock_pinecone_index):
        """Test dense retrieval."""
        retriever = DenseRetriever(index=mock_pinecone_index)
        query_embedding = [0.1, 0.2, 0.3, 0.4, 0.5]
        
        results = retriever.retrieve(query_embedding, top_k=5)
        
        assert len(results) == 2
        assert results[0]["id"] == "doc1"
        assert results[0]["score"] == 0.95

    def test_retrieve_with_filter(self, mock_pinecone_index):
        """Test dense retrieval with metadata filter."""
        retriever = DenseRetriever(index=mock_pinecone_index)
        query_embedding = [0.1, 0.2, 0.3]
        metadata_filter = {"user_id": "test_user"}
        
        results = retriever.retrieve(query_embedding, top_k=5, metadata_filter=metadata_filter)
        
        assert mock_pinecone_index.query.called


class TestSparseRetriever:
    """Test cases for SparseRetriever class."""

    def test_bm25_search(self):
        """Test BM25 keyword search."""
        retriever = SparseRetriever()
        documents = [
            "The quick brown fox jumps over the lazy dog",
            "A fast brown fox leaps above a sleepy canine",
            "Python programming language is great"
        ]
        retriever.index(documents)
        
        results = retriever.search("brown fox", top_k=2)
        
        assert len(results) > 0
        assert all("score" in r and "text" in r for r in results)

    def test_empty_search(self):
        """Test search with empty query."""
        retriever = SparseRetriever()
        retriever.index(["Some document text"])
        
        results = retriever.search("", top_k=5)
        
        assert results == []


class TestHybridFusion:
    """Test cases for HybridFusion class."""

    def test_reciprocal_rank_fusion(self):
        """Test RRF algorithm."""
        dense_results = [
            {"id": "doc1", "score": 0.95},
            {"id": "doc2", "score": 0.85},
            {"id": "doc3", "score": 0.75}
        ]
        sparse_results = [
            {"id": "doc2", "score": 0.90},
            {"id": "doc4", "score": 0.80},
            {"id": "doc1", "score": 0.70}
        ]
        
        fused_results = reciprocal_rank_fusion(dense_results, sparse_results, k=60)
        
        assert len(fused_results) > 0
        assert all("rrf_score" in r for r in fused_results)
        # doc2 should rank high as it appears in both lists
        assert fused_results[0]["id"] in ["doc1", "doc2"]

    def test_hybrid_retriever_combine(self):
        """Test hybrid retriever combining dense and sparse."""
        fusion = HybridFusion(k=60)
        
        dense_results = [{"id": "doc1", "score": 0.9}]
        sparse_results = [{"id": "doc2", "score": 0.8}]
        
        combined = fusion.combine(dense_results, sparse_results)
        
        assert len(combined) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
