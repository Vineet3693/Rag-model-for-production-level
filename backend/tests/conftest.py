"""Test configuration and fixtures for pytest."""
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Generator

# Set test environment variables
os.environ["APP_ENV"] = "test"
os.environ["GROQ_API_KEY"] = "test_groq_key"
os.environ["FIREBASE_PROJECT_ID"] = "test-project"
os.environ["PINECONE_API_KEY"] = "test_pinecone_key"
os.environ["REDIS_HOST"] = "localhost"
os.environ["REDIS_PORT"] = "6379"


@pytest.fixture
def mock_groq_client() -> MagicMock:
    """Mock Groq client for testing."""
    mock_client = MagicMock()
    mock_client.chat = MagicMock()
    mock_client.chat.completions = MagicMock()
    mock_client.chat.completions.create = AsyncMock(
        return_value=MagicMock(choices=[MagicMock(message=MagicMock(content="Test response"))])
    )
    return mock_client


@pytest.fixture
def mock_firebase_admin() -> MagicMock:
    """Mock Firebase Admin SDK."""
    with patch('firebase_admin.initialize_app') as mock_init:
        with patch('firebase_admin.auth') as mock_auth:
            with patch('firebase_admin.firestore') as mock_firestore:
                mock_auth.verify_id_token = AsyncMock(return_value={"uid": "test_user_id"})
                yield {"auth": mock_auth, "firestore": mock_firestore}


@pytest.fixture
def mock_pinecone() -> MagicMock:
    """Mock Pinecone client."""
    mock_index = MagicMock()
    mock_index.query = AsyncMock(
        return_value={
            "matches": [
                {"id": "doc1", "score": 0.95, "metadata": {"text": "Test content"}},
                {"id": "doc2", "score": 0.87, "metadata": {"text": "Another test"}}
            ]
        }
    )
    mock_index.upsert = AsyncMock(return_value=None)
    
    mock_pc = MagicMock()
    mock_pc.Index = MagicMock(return_value=mock_index)
    return mock_pc


@pytest.fixture
def mock_redis() -> MagicMock:
    """Mock Redis client."""
    mock_redis_client = MagicMock()
    mock_redis_client.get = AsyncMock(return_value=None)
    mock_redis_client.set = AsyncMock(return_value=True)
    mock_redis_client.delete = AsyncMock(return_value=True)
    mock_redis_client.exists = AsyncMock(return_value=False)
    return mock_redis_client


@pytest.fixture
def sample_query_request() -> dict:
    """Sample query request for testing."""
    return {
        "query": "What is the company's revenue policy?",
        "user_id": "test_user_123",
        "top_k": 5,
        "include_sources": True
    }


@pytest.fixture
def sample_document() -> dict:
    """Sample document for testing."""
    return {
        "filename": "test_policy.pdf",
        "content": "This is a test policy document content.",
        "metadata": {
            "source": "upload",
            "user_id": "test_user_123",
            "created_at": "2024-01-15T10:30:00Z"
        }
    }


@pytest.fixture
def sample_chunked_text() -> list:
    """Sample chunked text for testing."""
    return [
        {"text": "First chunk of text content", "metadata": {"chunk_id": 0}},
        {"text": "Second chunk with more details", "metadata": {"chunk_id": 1}},
        {"text": "Third chunk concluding the section", "metadata": {"chunk_id": 2}}
    ]


@pytest.fixture
def mock_embedding_model() -> MagicMock:
    """Mock embedding model."""
    mock_model = MagicMock()
    mock_model.encode = MagicMock(
        return_value=[[0.1, 0.2, 0.3, 0.4, 0.5] for _ in range(3)]
    )
    return mock_model


@pytest.fixture(scope="function")
def test_db_session():
    """Create a test database session."""
    # Setup test database
    yield
    # Teardown


@pytest.fixture
def mock_http_client() -> MagicMock:
    """Mock HTTP client for external API calls."""
    mock_client = MagicMock()
    mock_client.post = AsyncMock(return_value=MagicMock(status_code=200, json=lambda: {"result": "success"}))
    mock_client.get = AsyncMock(return_value=MagicMock(status_code=200, json=lambda: {"data": []}))
    return mock_client
