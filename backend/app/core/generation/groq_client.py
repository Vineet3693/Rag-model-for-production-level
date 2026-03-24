"""
Groq Client Module
Handles API calls to Groq LLM service
"""
from typing import List, Dict, Any, Optional
import os
import asyncio


class GroqClient:
    """
    Client for Groq API
    """
    
    def __init__(
        self,
        api_key: str = None,
        default_model: str = None
    ):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.default_model = default_model or os.getenv("GROQ_PRIMARY_MODEL", "llama3-70b-8192")
        self._client = None
    
    def _get_client(self):
        if self._client is None:
            try:
                from groq import AsyncGroq
                self._client = AsyncGroq(api_key=self.api_key)
            except ImportError:
                raise ImportError("Groq not installed. Run: pip install groq")
        return self._client
    
    async def generate(
        self,
        prompt: str,
        model: str = None,
        max_tokens: int = 2048,
        temperature: float = 0.1,
        top_p: float = 1.0,
        stream: bool = False
    ) -> str:
        """Generate text using Groq API"""
        client = self._get_client()
        model = model or self.default_model
        
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                stream=stream
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Groq API error: {str(e)}")
    
    async def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        **kwargs
    ) -> str:
        """Generate with automatic retry on failure"""
        last_error = None
        
        for attempt in range(max_retries):
            try:
                return await self.generate(prompt, **kwargs)
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        raise Exception(f"Failed after {max_retries} retries: {last_error}")
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = None,
        **kwargs
    ) -> str:
        """Chat with conversation history"""
        client = self._get_client()
        model = model or self.default_model
        
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Groq chat error: {str(e)}")
