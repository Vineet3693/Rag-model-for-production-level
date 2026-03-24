"""
CORS Configuration Middleware
Configures Cross-Origin Resource Sharing settings
"""
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional


def get_cors_config() -> dict:
    """
    Get CORS configuration based on environment
    """
    import os
    
    env = os.getenv("APP_ENV", "development")
    
    if env == "production":
        # Production: restrict to specific origins
        allowed_origins = [
            os.getenv("FRONTEND_URL", "https://your-app.firebaseapp.com"),
            os.getenv("API_URL", "https://api.your-domain.com"),
        ]
    else:
        # Development: allow all localhost origins
        allowed_origins = [
            "http://localhost:3000",
            "http://localhost:5173",
            "http://localhost:8080",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:8080",
        ]
        
        # Add any custom origins from environment
        custom_origins = os.getenv("ALLOWED_ORIGINS", "")
        if custom_origins:
            allowed_origins.extend([
                origin.strip() for origin in custom_origins.split(",")
            ])
    
    return {
        "allow_origins": allowed_origins,
        "allow_credentials": True,
        "allow_methods": ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        "allow_headers": [
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "Accept",
            "Origin",
            "Referer",
            "User-Agent",
            "X-Real-IP",
            "X-Forwarded-For",
        ],
        "expose_headers": [
            "X-Process-Time",
            "X-Request-ID",
            "X-RateLimit-Limit",
            "X-RateLimit-Remaining",
        ],
        "max_age": 600,  # 10 minutes
    }


def setup_cors(app, config: Optional[dict] = None):
    """
    Setup CORS middleware on FastAPI app
    """
    if config is None:
        config = get_cors_config()
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config["allow_origins"],
        allow_credentials=config["allow_credentials"],
        allow_methods=config["allow_methods"],
        allow_headers=config["allow_headers"],
        expose_headers=config.get("expose_headers", []),
        max_age=config.get("max_age", 600),
    )
    
    return app
