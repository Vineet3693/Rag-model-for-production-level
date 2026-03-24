"""Unit tests for the chunker module."""
import pytest
from backend.app.core.ingestion.chunker import TextChunker, ChunkStrategy


class TestTextChunker:
    """Test cases for TextChunker class."""

    def test_chunk_by_characters(self):
        """Test character-based chunking."""
        chunker = TextChunker(strategy=ChunkStrategy.CHARACTER, chunk_size=50, overlap=10)
        text = "This is a test document. " * 10
        
        chunks = chunker.chunk(text)
        
        assert len(chunks) > 0
        assert all(len(chunk["text"]) <= 60 for chunk in chunks)  # Allow small overflow for overlap

    def test_chunk_by_tokens(self):
        """Test token-based chunking."""
        chunker = TextChunker(strategy=ChunkStrategy.TOKEN, chunk_size=100, overlap=20)
        text = "This is a test document with multiple sentences. " * 20
        
        chunks = chunker.chunk(text)
        
        assert len(chunks) > 0
        assert all("text" in chunk for chunk in chunks)

    def test_chunk_by_sentences(self):
        """Test sentence-based chunking."""
        chunker = TextChunker(strategy=ChunkStrategy.SENTENCE, chunk_size=3, overlap=0)
        text = "First sentence. Second sentence. Third sentence. Fourth sentence."
        
        chunks = chunker.chunk(text)
        
        assert len(chunks) > 0
        assert all("text" in chunk for chunk in chunks)

    def test_chunk_with_metadata(self):
        """Test chunking with metadata preservation."""
        chunker = TextChunker(strategy=ChunkStrategy.CHARACTER, chunk_size=50)
        text = "Test content here."
        metadata = {"source": "test.pdf", "user_id": "123"}
        
        chunks = chunker.chunk(text, metadata=metadata)
        
        assert len(chunks) > 0
        assert all(chunk["metadata"]["source"] == "test.pdf" for chunk in chunks)

    def test_empty_text(self):
        """Test chunking empty text."""
        chunker = TextChunker(strategy=ChunkStrategy.CHARACTER)
        
        chunks = chunker.chunk("")
        
        assert chunks == []

    def test_small_text(self):
        """Test chunking text smaller than chunk size."""
        chunker = TextChunker(strategy=ChunkStrategy.CHARACTER, chunk_size=100)
        text = "Small text."
        
        chunks = chunker.chunk(text)
        
        assert len(chunks) == 1
        assert chunks[0]["text"] == text


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
