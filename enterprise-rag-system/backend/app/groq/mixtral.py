"""Mixtral model implementation for complex reasoning tasks."""
from typing import Optional, Dict, Any, List, AsyncGenerator
from groq import Groq, AsyncGroq
from ..groq.groq_config import GroqConfig


class Mixtral:
    """Mixtral 8x7B model wrapper for complex reasoning and analysis."""
    
    def __init__(self, config: Optional[GroqConfig] = None):
        self.config = config or GroqConfig()
        self.client = Groq(api_key=self.config.api_key)
        self.async_client = AsyncGroq(api_key=self.config.api_key)
        self.model_name = "mixtral-8x7b-32768"
    
    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Generate response using Mixtral."""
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
        """Async generation using Mixtral."""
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
        """Stream response using Mixtral."""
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
            "context_window": 32768,
            "max_output_tokens": 32768,
            "use_case": "Complex reasoning and multi-step analysis",
        }
