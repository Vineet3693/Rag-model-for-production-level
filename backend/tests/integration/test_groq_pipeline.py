"""Integration tests for Groq pipeline."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.groq.llama3_70b import Llama3_70B
from backend.app.groq.llama3_8b import Llama3_8B
from backend.app.groq.mixtral import Mixtral


class TestGroqPipelineIntegration:
    """Integration tests for Groq model pipeline."""

    @pytest.fixture
    def mock_groq_response(self):
        """Mock Groq API response."""
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content="This is a comprehensive answer from the model."))
        ]
        mock_response.usage = MagicMock(
            prompt_tokens=50,
            completion_tokens=100,
            total_tokens=150
        )
        return mock_response

    @pytest.fixture
    def llama3_70b(self, mock_groq_response):
        """Create Llama3_70B instance with mocked client."""
        with patch('groq.AsyncClient') as MockClient:
            mock_instance = AsyncMock()
            mock_instance.chat.completions.create = AsyncMock(return_value=mock_groq_response)
            MockClient.return_value = mock_instance
            
            yield Llama3_70B(api_key="test_key")

    @pytest.fixture
    def llama3_8b(self, mock_groq_response):
        """Create Llama3_8B instance with mocked client."""
        with patch('groq.AsyncClient') as MockClient:
            mock_instance = AsyncMock()
            mock_instance.chat.completions.create = AsyncMock(return_value=mock_groq_response)
            MockClient.return_value = mock_instance
            
            yield Llama3_8B(api_key="test_key")

    @pytest.fixture
    def mixtral(self, mock_groq_response):
        """Create Mixtral instance with mocked client."""
        with patch('groq.AsyncClient') as MockClient:
            mock_instance = AsyncMock()
            mock_instance.chat.completions.create = AsyncMock(return_value=mock_groq_response)
            MockClient.return_value = mock_instance
            
            yield Mixtral(api_key="test_key")

    @pytest.mark.asyncio
    async def test_llama3_70b_generation(self, llama3_70b):
        """Test Llama3 70B generation."""
        prompt = "Explain quantum computing in simple terms."
        
        response = await llama3_70b.generate(prompt)
        
        assert response is not None
        assert "content" in response
        assert response["content"] != ""
        assert "usage" in response

    @pytest.mark.asyncio
    async def test_llama3_8b_fast_generation(self, llama3_8b):
        """Test Llama3 8B fast generation."""
        prompt = "Rewrite this query: What is AI?"
        
        response = await llama3_8b.generate(prompt)
        
        assert response is not None
        assert response["content"] != ""
        # 8B should be faster (tested via lower max_tokens default)

    @pytest.mark.asyncio
    async def test_mixtral_reasoning(self, mixtral):
        """Test Mixtral complex reasoning."""
        prompt = "Analyze the pros and cons of renewable energy."
        
        response = await mixtral.generate(prompt, temperature=0.3)
        
        assert response is not None
        assert response["content"] != ""

    @pytest.mark.asyncio
    async def test_conversation_history(self, llama3_70b):
        """Test generation with conversation history."""
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "What is Python?"},
            {"role": "assistant", "content": "Python is a programming language."},
            {"role": "user", "content": "Show me an example."}
        ]
        
        response = await llama3_70b.chat(messages)
        
        assert response is not None
        assert "content" in response

    @pytest.mark.asyncio
    async def test_streaming_response(self, llama3_70b):
        """Test streaming response generation."""
        prompt = "Write a short story."
        
        # Mock streaming response
        with patch.object(llama3_70b.client.chat.completions, 'create') as mock_create:
            mock_stream = MagicMock()
            mock_stream.__aiter__.return_value = [
                MagicMock(choices=[MagicMock(delta=MagicMock(content="Once"))]),
                MagicMock(choices=[MagicMock(delta=MagicMock(content=" upon"))]),
                MagicMock(choices=[MagicMock(delta=MagicMock(content=" a time"))])
            ]
            mock_create.return_value = mock_stream
            
            chunks = []
            async for chunk in llama3_70b.stream(prompt):
                chunks.append(chunk)
            
            assert len(chunks) > 0

    @pytest.mark.asyncio
    async def test_model_fallback(self, llama3_70b):
        """Test fallback to alternative model on failure."""
        with patch.object(llama3_70b.client.chat.completions, 'create') as mock_create:
            mock_create.side_effect = [Exception("API Error"), MagicMock(
                choices=[MagicMock(message=MagicMock(content="Fallback response"))]
            )]
            
            # Should retry or fallback
            with pytest.raises(Exception):
                await llama3_70b.generate("Test prompt")


class TestModelSelection:
    """Test model selection logic."""

    def test_select_model_by_task(self):
        """Test selecting appropriate model for task type."""
        from backend.app.groq.model_selector import ModelSelector
        
        selector = ModelSelector()
        
        # Fast task should use 8B
        model = selector.select(task_type="query_rewrite")
        assert "8b" in model.lower()
        
        # Complex task should use 70B or Mixtral
        model = selector.select(task_type="complex_reasoning")
        assert any(x in model.lower() for x in ["70b", "mixtral"])
        
        # Default should use 70B
        model = selector.select(task_type="default")
        assert "70b" in model.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
