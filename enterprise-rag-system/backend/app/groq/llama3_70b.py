"""Llama3 70B model implementation for main generation."""
import asyncio
from typing import Optional, Dict, Any, List, AsyncGenerator
from groq import Groq, AsyncGroq
from ..groq.groq_config import GroqConfig


class Llama3_70B:
    """Llama3 70B model wrapper for high-quality generation."""
    
    def __init__(self, config: Optional[GroqConfig] = None):
        self.config = config or GroqConfig()
        self.client = Groq(api_key=self.config.api_key)
        self.async_client = AsyncGroq(api_key=self.config.api_key)
        self.model_name = "llama3-70b-8192"
    
    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Generate response using Llama3 70B."""
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature or self.config.temperature,
            max_tokens=max_tokens or self.config.max_tokens,
            **kwargs
        )
        return response.choices[0].message.content
    
    async def generate_async(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Async generation using Llama3 70B."""
        response = await self.async_client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature or self.config.temperature,
            max_tokens=max_tokens or self.config.max_tokens,
            **kwargs
        )
        return response.choices[0].message.content
    
    async def stream_async(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """Stream response using Llama3 70B."""
        stream = await self.async_client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature or self.config.temperature,
            max_tokens=max_tokens or self.config.max_tokens,
            stream=True,
            **kwargs
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information."""
        return {
            "model": self.model_name,
            "provider": "Groq",
            "context_window": 8192,
            "max_output_tokens": 8192,
        }
