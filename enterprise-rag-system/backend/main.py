"""
FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from app.api.routes import api_router
from app.core.pipeline.rag_pipeline import RAGPipeline
from app.firebase.firebase_admin import initialize_firebase
from app.monitoring.prometheus_metrics import setup_prometheus


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    print("🚀 Starting Enterprise RAG System...")
    
    # Initialize Firebase
    initialize_firebase()
    
    # Initialize RAG Pipeline
    app.state.rag_pipeline = RAGPipeline()
    
    # Setup Prometheus metrics
    setup_prometheus()
    
    yield
    
    # Shutdown
    print("👋 Shutting down Enterprise RAG System...")


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Enterprise RAG System",
        description="Production-ready RAG system with Firebase, Groq, and hybrid retrieval",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=os.getenv(
            "ALLOWED_ORIGINS", 
            "http://localhost:3000,http://localhost:5173"
        ).split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API routes
    app.include_router(api_router, prefix="/api/v1")
    
    # Health check endpoint
    @app.get("/health", tags=["Health"])
    async def health_check():
        return {
            "status": "healthy",
            "version": "1.0.0"
        }
    
    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("APP_PORT", "8000")),
        reload=os.getenv("APP_ENV", "development") == "development",
    )
