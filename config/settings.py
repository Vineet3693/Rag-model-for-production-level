"""
Enterprise RAG System - Main Configuration Settings
"""

from pydantic import BaseSettings, Field
from typing import Optional, List
import os


class GroqSettings(BaseSettings):
    """Groq LLM API Configuration"""
    api_key: str = Field(default="", env="GROQ_API_KEY")
    primary_model: str = Field(default="llama3-70b-8192", env="GROQ_PRIMARY_MODEL")
    fast_model: str = Field(default="llama3-8b-8192", env="GROQ_FAST_MODEL")
    reasoning_model: str = Field(default="mixtral-8x7b-32768", env="GROQ_REASONING_MODEL")
    max_tokens: int = Field(default=2048, env="GROQ_MAX_TOKENS")
    temperature: float = Field(default=0.1, env="GROQ_TEMPERATURE")
    timeout: int = Field(default=30, env="GROQ_TIMEOUT")
    max_retries: int = Field(default=3, env="GROQ_MAX_RETRIES")


class FirebaseSettings(BaseSettings):
    """Firebase Configuration"""
    project_id: str = Field(default="", env="FIREBASE_PROJECT_ID")
    private_key: str = Field(default="", env="FIREBASE_PRIVATE_KEY")
    client_email: str = Field(default="", env="FIREBASE_CLIENT_EMAIL")
    storage_bucket: str = Field(default="", env="FIREBASE_STORAGE_BUCKET")
    database_url: str = Field(default="", env="FIREBASE_DATABASE_URL")
    api_key: str = Field(default="", env="FIREBASE_API_KEY")
    auth_domain: str = Field(default="", env="FIREBASE_AUTH_DOMAIN")


class PineconeSettings(BaseSettings):
    """Pinecone Vector Database Configuration"""
    api_key: str = Field(default="", env="PINECONE_API_KEY")
    environment: str = Field(default="us-east-1", env="PINECONE_ENV")
    index_name: str = Field(default="rag-enterprise", env="PINECONE_INDEX_NAME")
    dimension: int = Field(default=1024, env="PINECONE_DIMENSION")
    metric: str = Field(default="cosine", env="PINECONE_METRIC")


class RedisSettings(BaseSettings):
    """Redis Cache Configuration"""
    host: str = Field(default="localhost", env="REDIS_HOST")
    port: int = Field(default=6379, env="REDIS_PORT")
    password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")
    db: int = Field(default=0, env="REDIS_DB")
    ttl: int = Field(default=3600, env="REDIS_TTL")
    max_connections: int = Field(default=50, env="REDIS_MAX_CONNECTIONS")


class LangSmithSettings(BaseSettings):
    """LangSmith Tracing Configuration"""
    api_key: str = Field(default="", env="LANGCHAIN_API_KEY")
    project: str = Field(default="enterprise-rag", env="LANGCHAIN_PROJECT")
    tracing_enabled: bool = Field(default=True, env="LANGCHAIN_TRACING_V2")
    endpoint: str = Field(default="https://api.smith.langchain.com", env="LANGCHAIN_ENDPOINT")


class LangFuseSettings(BaseSettings):
    """LangFuse Self-hosted Configuration"""
    public_key: str = Field(default="", env="LANGFUSE_PUBLIC_KEY")
    secret_key: str = Field(default="", env="LANGFUSE_SECRET_KEY")
    host: str = Field(default="http://localhost:3000", env="LANGFUSE_HOST")


class CohereSettings(BaseSettings):
    """Cohere Reranker Configuration"""
    api_key: str = Field(default="", env="COHERE_API_KEY")
    model: str = Field(default="rerank-english-v2.0", env="COHERE_MODEL")
    top_n: int = Field(default=5, env="COHERE_TOP_N")


class AppSettings(BaseSettings):
    """Application Configuration"""
    env: str = Field(default="development", env="APP_ENV")
    port: int = Field(default=8000, env="APP_PORT")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    max_requests_per_minute: int = Field(default=60, env="MAX_REQUESTS_PER_MINUTE")
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    debug: bool = Field(default=False, env="DEBUG")


class Settings(BaseSettings):
    """Main Application Settings"""
    groq: GroqSettings = GroqSettings()
    firebase: FirebaseSettings = FirebaseSettings()
    pinecone: PineconeSettings = PineconeSettings()
    redis: RedisSettings = RedisSettings()
    langsmith: LangSmithSettings = LangSmithSettings()
    langfuse: LangFuseSettings = LangFuseSettings()
    cohere: CohereSettings = CohereSettings()
    app: AppSettings = AppSettings()
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get global settings instance"""
    return settings
