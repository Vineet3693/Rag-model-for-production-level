import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Application
    APP_NAME: str = "Enterprise RAG System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Groq LLM
    GROQ_API_KEY: str
    GROQ_MODEL_MAIN: str = "llama3-70b-8192"
    GROQ_MODEL_FAST: str = "llama3-8b-8192"
    GROQ_MODEL_REASON: str = "mixtral-8x7b-32768"
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    
    # Firebase
    FIREBASE_PROJECT_ID: str
    FIREBASE_CLIENT_EMAIL: str
    FIREBASE_PRIVATE_KEY: str
    FIREBASE_STORAGE_BUCKET: Optional[str] = None
    
    # Pinecone (Production Vector DB)
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENVIRONMENT: str = "us-east-1"
    PINECONE_INDEX_NAME: str = "enterprise-rag"
    
    # ChromaDB (Local Development)
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    
    # Redis Cache
    REDIS_URL: str = "redis://localhost:6379"
    CACHE_TTL: int = 3600  # 1 hour
    
    # Cohere Re-ranking
    COHERE_API_KEY: Optional[str] = None
    COHERE_MODEL: str = "rerank-english-v3.0"
    RERANK_TOP_K: int = 5
    
    # Embedding Model
    EMBEDDING_MODEL: str = "BAAI/bge-large-en-v1.5"
    EMBEDDING_DIMENSION: int = 1024
    
    # Chunking Strategy
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 0.2  # 20%
    
    # Evaluation Thresholds
    MIN_FAITHFULNESS: float = 0.90
    MIN_RELEVANCY: float = 0.88
    MIN_PRECISION: float = 0.85
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Guardrails
    ENABLE_PII_DETECTION: bool = True
    ENABLE_TOXICITY_FILTER: bool = True
    MAX_HALLUCINATION_SCORE: float = 0.05
    
    # Monitoring
    LANGSMITH_API_KEY: Optional[str] = None
    LANGFUSE_PUBLIC_KEY: Optional[str] = None
    LANGFUSE_SECRET_KEY: Optional[str] = None
    MLFLOW_TRACKING_URI: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
