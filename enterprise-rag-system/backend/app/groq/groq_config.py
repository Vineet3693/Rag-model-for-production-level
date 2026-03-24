"""Groq API configuration and settings."""
import os
from typing import Optional, Dict, Any
from pydantic import BaseModel


class GroqConfig(BaseModel):
    """Configuration for Groq API client."""
    
    api_key: str = os.getenv("GROQ_API_KEY", "")
    primary_model: str = os.getenv("GROQ_PRIMARY_MODEL", "llama3-70b-8192")
    fast_model: str = os.getenv("GROQ_FAST_MODEL", "llama3-8b-8192")
    reasoning_model: str = os.getenv("GROQ_REASONING_MODEL", "mixtral-8x7b-32768")
    max_tokens: int = int(os.getenv("GROQ_MAX_TOKENS", "2048"))
    temperature: float = float(os.getenv("GROQ_TEMPERATURE", "0.1"))
    top_p: float = 1.0
    timeout: int = 30
    max_retries: int = 3
    base_url: str = "https://api.groq.com/openai/v1"
    
    # Rate limiting
    requests_per_minute: int = 60
    tokens_per_minute: int = 100000
    
    class Config:
        arbitrary_types_allowed = True
    
    def get_model_config(self, model_type: str = "primary") -> Dict[str, Any]:
        """Get configuration for specific model type."""
        model_map = {
            "primary": self.primary_model,
            "fast": self.fast_model,
            "reasoning": self.reasoning_model,
        }
        
        return {
            "model": model_map.get(model_type, self.primary_model),
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "timeout": self.timeout,
        }
    
    def validate_api_key(self) -> bool:
        """Validate that API key is set."""
        return bool(self.api_key and self.api_key.startswith("gsk_"))
    
    @classmethod
    def from_env(cls) -> "GroqConfig":
        """Create config from environment variables."""
        return cls()
