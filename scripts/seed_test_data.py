#!/usr/bin/env python3
"""Seed test data for development and testing."""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.firebase.firestore_client import FirestoreClient


def seed_test_data(num_documents: int = 10, num_queries: int = 50):
    """Seed test data into Firestore.
    
    Args:
        num_documents: Number of test documents to create
        num_queries: Number of test queries to create
    """
    print("🌱 Seeding test data...")
    
    db = FirestoreClient()
    
    # Sample test documents
    sample_docs = [
        {
            "title": "Enterprise RAG Architecture Guide",
            "content": "This document describes the architecture of our enterprise RAG system including ingestion, embedding, retrieval, and generation layers.",
            "category": "technical",
            "tags": ["rag", "architecture", "enterprise"]
        },
        {
            "title": "Firebase Integration Best Practices",
            "content": "Learn how to integrate Firebase Authentication, Firestore, and Storage into your applications securely and efficiently.",
            "category": "tutorial",
            "tags": ["firebase", "integration", "security"]
        },
        {
            "title": "Groq LLM Performance Optimization",
            "content": "Tips and techniques for optimizing LLM performance when using Groq's inference engine including batching and caching strategies.",
            "category": "performance",
            "tags": ["groq", "llm", "optimization"]
        },
        {
            "title": "Vector Search with Pinecone",
            "content": "Complete guide to implementing vector search using Pinecone including index configuration and query optimization.",
            "category": "technical",
            "tags": ["pinecone", "vector-search", "embeddings"]
        },
        {
            "title": "RAG Evaluation Framework",
            "content": "Comprehensive framework for evaluating RAG systems using RAGAS, TruLens, and custom metrics.",
            "category": "evaluation",
            "tags": ["ragas", "trulens", "evaluation"]
        }
    ]
    
    # Seed documents
    print(f"📄 Creating {num_documents} test documents...")
    docs_ref = db.collection("documents")
    
    for i in range(num_documents):
        doc_template = sample_docs[i % len(sample_docs)]
        doc_data = {
            **doc_template,
            "user_id": f"test_user_{i % 3}",
            "created_at": datetime.utcnow() - timedelta(days=random.randint(0, 30)),
            "updated_at": datetime.utcnow(),
            "status": "active",
            "chunk_count": random.randint(5, 20),
            "embedding_model": "BAAI/bge-large-en-v1.5"
        }
        
        doc_ref = docs_ref.add(doc_data)
        if (i + 1) % 10 == 0:
            print(f"   Created {i + 1}/{num_documents} documents...")
    
    print(f"✅ Created {num_documents} documents")
    
    # Seed queries
    print(f"💬 Creating {num_queries} test queries...")
    queries_ref = db.collection("queries")
    
    sample_queries = [
        "How does the RAG pipeline work?",
        "What are the best practices for Firebase security?",
        "How can I optimize Groq API calls?",
        "Explain vector search and embeddings",
        "What evaluation metrics should I use?",
        "How to handle large document uploads?",
        "What is hybrid retrieval?",
        "How does caching improve performance?",
        "Can I use custom embedding models?",
        "How to monitor RAG system performance?"
    ]
    
    for i in range(num_queries):
        query_template = sample_queries[i % len(sample_queries)]
        query_data = {
            "query_text": f"{query_template} (variant {i})",
            "user_id": f"test_user_{i % 3}",
            "session_id": f"session_{i % 10}",
            "created_at": datetime.utcnow() - timedelta(hours=random.randint(0, 72)),
            "response": f"This is a test response for query variant {i}. The RAG system retrieved relevant documents and generated this answer.",
            "retrieved_docs": [f"doc_{j}" for j in random.sample(range(num_documents), min(3, num_documents))],
            "latency_ms": random.uniform(100, 2000),
            "model_used": random.choice(["llama3-70b-8192", "llama3-8b-8192", "mixtral-8x7b-32768"]),
            "feedback": None
        }
        
        queries_ref.add(query_data)
        if (i + 1) % 10 == 0:
            print(f"   Created {i + 1}/{num_queries} queries...")
    
    print(f"✅ Created {num_queries} queries")
    
    # Seed feedback
    print("⭐ Creating test feedback...")
    feedback_ref = db.collection("feedback")
    
    for i in range(min(20, num_queries)):
        feedback_data = {
            "query_id": f"query_{i}",
            "user_id": f"test_user_{i % 3}",
            "rating": random.choice([1, 2, 3, 4, 5]),
            "comment": random.choice([
                "Very helpful!",
                "Good response but could be better",
                "Not quite what I was looking for",
                "Excellent answer!",
                ""
            ]),
            "created_at": datetime.utcnow() - timedelta(hours=random.randint(0, 48))
        }
        
        feedback_ref.add(feedback_data)
    
    print("✅ Created 20 feedback entries")
    
    print("\n🎉 Test data seeding complete!")
    print(f"   Documents: {num_documents}")
    print(f"   Queries: {num_queries}")
    print(f"   Feedback: 20")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Seed test data")
    parser.add_argument(
        "--documents",
        type=int,
        default=10,
        help="Number of test documents (default: 10)"
    )
    parser.add_argument(
        "--queries",
        type=int,
        default=50,
        help="Number of test queries (default: 50)"
    )
    
    args = parser.parse_args()
    
    try:
        seed_test_data(
            num_documents=args.documents,
            num_queries=args.queries
        )
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
