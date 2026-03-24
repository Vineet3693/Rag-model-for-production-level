"""Groq Client Module"""
from groq import AsyncGroq
import os


class GroqClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.client = AsyncGroq(api_key=self.api_key)
    
    async def chat(self, messages: list, model: str = "llama3-70b-8192", **kwargs) -> str:
        response = await self.client.chat.completions.create(model=model, messages=messages, **kwargs)
        return response.choices[0].message.content
    
    async def generate(self, prompt: str, **kwargs) -> str:
        return await self.chat([{"role": "user", "content": prompt}], **kwargs)
