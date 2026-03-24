"""Unit tests for Groq client."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.groq.client import GroqClient


class TestGroqClient:
    """Test cases for GroqClient class."""

    @pytest.fixture
    def mock_groq_response(self):
        """Mock Groq API response."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock(message=MagicMock(content="This is a test response from Groq."))]
        mock_response.usage = MagicMock(prompt_tokens=50, completion_tokens=100, total_tokens=150)
        return mock_response

    @pytest.fixture
    def groq_client(self, mock_groq_response):
        """Create GroqClient with mocked API."""
        with patch('groq.AsyncClient') as MockClient:
            mock_instance = AsyncMock()
            mock_instance.chat.completions.create = AsyncMock(return_value=mock_groq_response)
            MockClient.return_value = mock_instance
            
            client = GroqClient(api_key="test_key")
            yield client

    @pytest.mark.asyncio
    async def test_generate_response(self, groq_client, mock_groq_response):
        """Test generating a response from Groq."""
        prompt = "What is the capital of France?"
        
        response = await groq_client.generate(prompt, model="llama3-8b-8192")
        
        assert response is not None
        assert "content" in response
        assert response["content"] == "This is a test response from Groq."

    @pytest.mark.asyncio
    async def test_generate_with_temperature(self, groq_client):
        """Test generation with custom temperature."""
        prompt = "Explain quantum computing."
        
        await groq_client.generate(prompt, temperature=0.7, model="llama3-70b-8192")
        
        call_args = groq_client.client.chat.completions.create.call_args
        assert call_args[1]["temperature"] == 0.7

    @pytest.mark.asyncio
    async def test_generate_with_max_tokens(self, groq_client):
        """Test generation with max tokens limit."""
        prompt = "Summarize this document."
        
        await groq_client.generate(prompt, max_tokens=500)
        
        call_args = groq_client.client.chat.completions.create.call_args
        assert call_args[1]["max_tokens"] == 500

    @pytest.mark.asyncio
    async def test_chat_completion(self, groq_client):
        """Test chat completion with conversation history."""
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello!"}
        ]
        
        response = await groq_client.chat(messages)
        
        assert response is not None
        assert "content" in response

    def test_model_validation(self):
        """Test model name validation."""
        client = GroqClient(api_key="test_key")
        
        valid_models = ["llama3-8b-8192", "llama3-70b-8192", "mixtral-8x7b-32768"]
        for model in valid_models:
            assert client._validate_model(model) is True
        
        invalid_model = "invalid-model"
        assert client._validate_model(invalid_model) is False

    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling for API failures."""
        with patch('groq.AsyncClient') as MockClient:
            mock_instance = AsyncMock()
            mock_instance.chat.completions.create = AsyncMock(
                side_effect=Exception("API Error")
            )
            MockClient.return_value = mock_instance
            
            client = GroqClient(api_key="test_key")
            
            with pytest.raises(Exception):
                await client.generate("Test prompt")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
