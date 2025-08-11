from abc import ABC, abstractmethod
from typing import List, Dict, Any


class LLMInterface(ABC):
    """Abstract interface for LLM providers to enable easy switching between OpenAI and local models"""
    
    @abstractmethod
    async def generate_response(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Generate a response from the LLM"""
        pass
    
    @abstractmethod
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embeddings for text"""
        pass


class OpenAIProvider(LLMInterface):
    def __init__(self, api_key: str):
        import openai
        self.client = openai.AsyncOpenAI(api_key=api_key)
    
    async def generate_response(self, messages: List[Dict[str, str]], **kwargs) -> str:
        response = await self.client.chat.completions.create(
            model=kwargs.get("model", "gpt-3.5-turbo"),
            messages=messages,
            max_tokens=kwargs.get("max_tokens", 1500),
            temperature=kwargs.get("temperature", 0.7)
        )
        return response.choices[0].message.content
    
    async def generate_embedding(self, text: str) -> List[float]:
        response = await self.client.embeddings.create(
            model="text-embedding-ada-002",
            input=text
        )
        return response.data[0].embedding


class LocalLLMProvider(LLMInterface):
    """Placeholder for future local LLM implementation"""
    
    def __init__(self, model_path: str):
        self.model_path = model_path
        # Future: Initialize local model here
        
    async def generate_response(self, messages: List[Dict[str, str]], **kwargs) -> str:
        # Future: Implement local LLM inference
        raise NotImplementedError("Local LLM provider not yet implemented")
    
    async def generate_embedding(self, text: str) -> List[float]:
        # Future: Implement local embedding generation
        raise NotImplementedError("Local embedding provider not yet implemented")