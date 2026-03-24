"""Integration tests for the complete RAG pipeline."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.core.pipeline.rag_pipeline import RAGPipeline
from backend.app.models.query import QueryRequest, QueryResponse


class TestRAGPipelineIntegration:
    """Integration tests for the full RAG pipeline."""

    @pytest.fixture
    def mock_components(self):
        """Mock all pipeline components."""
        mocks = {}
        
        # Mock embedding model
        mocks["embedding_model"] = MagicMock()
        mocks["embedding_model"].encode = MagicMock(
            return_value=[[0.1, 0.2, 0.3, 0.4, 0.5]]
        )
        
        # Mock vector store
        mocks["vector_store"] = MagicMock()
        mocks["vector_store"].query = AsyncMock(
            return_value=[
                {"id": "doc1", "text": "Relevant content 1", "score": 0.95},
                {"id": "doc2", "text": "Relevant content 2", "score": 0.87}
            ]
        )
        
        # Mock reranker
        mocks["reranker"] = MagicMock()
        mocks["reranker"].rerank = AsyncMock(
            return_value=[
                {"id": "doc2", "text": "Relevant content 2", "score": 0.92},
                {"id": "doc1", "text": "Relevant content 1", "score": 0.89}
            ]
        )
        
        # Mock Groq client
        mocks["groq_client"] = MagicMock()
        mocks["groq_client"].generate = AsyncMock(
            return_value={
                "content": "Based on the documents, the answer is...",
                "usage": {"total_tokens": 150}
            }
        )
        
        # Mock cache
        mocks["cache"] = MagicMock()
        mocks["cache"].get = AsyncMock(return_value=None)
        mocks["cache"].set = AsyncMock(return_value=True)
        
        return mocks

    @pytest.fixture
    def pipeline(self, mock_components):
        """Create RAGPipeline with mocked components."""
        with patch('backend.app.core.pipeline.rag_pipeline.EmbeddingModel', return_value=mock_components["embedding_model"]):
            with patch('backend.app.core.pipeline.rag_pipeline.VectorStore', return_value=mock_components["vector_store"]):
                with patch('backend.app.core.pipeline.rag_pipeline.Reranker', return_value=mock_components["reranker"]):
                    with patch('backend.app.core.pipeline.rag_pipeline.GroqClient', return_value=mock_components["groq_client"]):
                        with patch('backend.app.core.pipeline.rag_pipeline.CacheManager', return_value=mock_components["cache"]):
                            yield RAGPipeline()

    @pytest.mark.asyncio
    async def test_full_query_pipeline(self, pipeline, mock_components):
        """Test complete query processing pipeline."""
        request = QueryRequest(
            query="What is the revenue policy?",
            user_id="test_user_123",
            top_k=5
        )
        
        response = await pipeline.process_query(request)
        
        assert response is not None
        assert isinstance(response, QueryResponse)
        assert response.answer != ""
        assert len(response.sources) > 0

    @pytest.mark.asyncio
    async def test_cache_hit(self, pipeline, mock_components):
        """Test pipeline with cache hit."""
        cached_response = QueryResponse(
            answer="Cached answer",
            sources=[{"id": "doc1", "text": "Cached content"}],
            query="What is the revenue policy?"
        )
        mock_components["cache"].get = AsyncMock(return_value=cached_response.model_dump_json())
        
        request = QueryRequest(query="What is the revenue policy?", user_id="test_user_123")
        response = await pipeline.process_query(request)
        
        assert response.answer == "Cached answer"
        mock_components["cache"].get.assert_called_once()

    @pytest.mark.asyncio
    async def test_cache_miss_and_set(self, pipeline, mock_components):
        """Test pipeline with cache miss and subsequent cache set."""
        mock_components["cache"].get = AsyncMock(return_value=None)
        
        request = QueryRequest(query="New question", user_id="test_user_123")
        await pipeline.process_query(request)
        
        mock_components["cache"].get.assert_called_once()
        mock_components["cache"].set.assert_called_once()

    @pytest.mark.asyncio
    async def test_pipeline_with_sources(self, pipeline, mock_components):
        """Test pipeline returning sources."""
        request = QueryRequest(
            query="Explain the policy",
            user_id="test_user_123",
            include_sources=True
        )
        
        response = await pipeline.process_query(request)
        
        assert response.sources is not None
        assert len(response.sources) > 0
        assert all("id" in s and "text" in s for s in response.sources)

    @pytest.mark.asyncio
    async def test_pipeline_error_handling(self, pipeline, mock_components):
        """Test pipeline error handling."""
        mock_components["groq_client"].generate = AsyncMock(
            side_effect=Exception("API Error")
        )
        
        request = QueryRequest(query="Test query", user_id="test_user_123")
        
        with pytest.raises(Exception):
            await pipeline.process_query(request)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
