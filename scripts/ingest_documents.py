#!/usr/bin/env python3
"""Manual document ingestion script for Enterprise RAG System."""

import argparse
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.ingestion.document_loader import DocumentLoader
from app.core.ingestion.text_cleaner import TextCleaner
from app.core.ingestion.chunker import Chunker
from app.core.embedding.embedding_model import EmbeddingModel
from app.core.embedding.vector_store import VectorStore


def ingest_documents(
    input_path: str,
    file_type: str = "auto",
    chunk_size: int = 512,
    chunk_overlap: int = 50,
    batch_size: int = 100
):
    """Ingest documents into the vector store.
    
    Args:
        input_path: Path to file or directory
        file_type: Type of file (pdf, docx, csv, txt, auto)
        chunk_size: Maximum chunk size in characters
        chunk_overlap: Overlap between chunks
        batch_size: Batch size for embeddings
    """
    print(f"🚀 Starting document ingestion from: {input_path}")
    
    # Initialize components
    loader = DocumentLoader()
    cleaner = TextCleaner()
    chunker = Chunker(strategy="semantic", max_length=chunk_size, overlap=chunk_overlap)
    embedder = EmbeddingModel(model_name="BAAI/bge-large-en-v1.5")
    vector_store = VectorStore()
    
    # Load documents
    print("📄 Loading documents...")
    documents = loader.load(input_path, file_type=file_type)
    print(f"   Loaded {len(documents)} documents")
    
    # Clean and chunk
    print("🧹 Cleaning and chunking...")
    all_chunks = []
    for doc in documents:
        cleaned_text = cleaner.clean(doc["text"])
        chunks = chunker.split(cleaned_text)
        for chunk in chunks:
            chunk["metadata"].update(doc["metadata"])
            all_chunks.append(chunk)
    
    print(f"   Created {len(all_chunks)} chunks")
    
    # Generate embeddings
    print("🔢 Generating embeddings...")
    texts = [chunk["text"] for chunk in all_chunks]
    embeddings = []
    
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        batch_embeddings = embedder.embed(batch)
        embeddings.extend(batch_embeddings)
        print(f"   Processed {min(i + batch_size, len(texts))}/{len(texts)} chunks")
    
    # Store in vector database
    print("💾 Storing in vector database...")
    ids = [f"chunk_{i}" for i in range(len(all_chunks))]
    metadatas = [chunk["metadata"] for chunk in all_chunks]
    
    vector_store.upsert(ids=ids, embeddings=embeddings, metadatas=metadatas)
    
    print("✅ Ingestion complete!")
    print(f"   Total chunks: {len(all_chunks)}")
    print(f"   Total embeddings: {len(embeddings)}")


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into RAG system")
    parser.add_argument(
        "input_path",
        help="Path to file or directory to ingest"
    )
    parser.add_argument(
        "--type",
        choices=["pdf", "docx", "csv", "txt", "auto"],
        default="auto",
        help="File type (default: auto)"
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=512,
        help="Maximum chunk size (default: 512)"
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=50,
        help="Chunk overlap (default: 50)"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Embedding batch size (default: 100)"
    )
    
    args = parser.parse_args()
    
    try:
        ingest_documents(
            input_path=args.input_path,
            file_type=args.type,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap,
            batch_size=args.batch_size
        )
    except Exception as e:
        print(f"❌ Error during ingestion: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
