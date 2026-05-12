from abc import ABC, abstractmethod
from typing import List, Dict
import os

# Lazy imports to avoid forcing unused dependencies
class LLMProvider(ABC):
    """Model-agnostic interface. All agents talk through this."""
    
    @abstractmethod
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.3) -> str:
        """
        messages: [{"role": "system"|"user"|"assistant", "content": "..."}]
        Returns: generated text string
        """
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass


class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str, model: str, base_url: str = None):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
    
    def generate(self, messages, temperature=0.3) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    @property
    def name(self) -> str:
        return f"openai-{self.model}"


class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str):
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
        self.model_name = model
    
    def generate(self, messages, temperature=0.3) -> str:
        # Convert OpenAI-style messages to Gemini format
        system_prompt = ""
        user_parts = []
        
        for m in messages:
            if m["role"] == "system":
                system_prompt = m["content"]
            elif m["role"] == "user":
                user_parts.append(m["content"])
            elif m["role"] == "assistant":
                user_parts.append(f"[Previous response]: {m['content']}")
        
        full_prompt = f"{system_prompt}\n\n{' '.join(user_parts)}" if system_prompt else "\n\n".join(user_parts)
        
        response = self.model.generate_content(
            full_prompt,
            generation_config={"temperature": temperature}
        )
        return response.text
    
    @property
    def name(self) -> str:
        return f"gemini-{self.model_name}"


class OllamaProvider(LLMProvider):
    def __init__(self, base_url: str, model: str):
        import openai
        # Ollama is OpenAI-compatible
        self.client = openai.OpenAI(base_url=f"{base_url}/v1", api_key="ollama")
        self.model = model
    
    def generate(self, messages, temperature=0.3) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    @property
    def name(self) -> str:
        return f"ollama-{self.model}"


class ProviderFactory:
    @staticmethod
    def create(provider_type: str = None) -> LLMProvider:
        from config.settings import settings
        
        ptype = (provider_type or settings.LLM_PROVIDER).lower()
        
        if ptype == "openai":
            return OpenAIProvider(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL
            )
        elif ptype == "openai-compatible":
            return OpenAIProvider(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL,
                base_url=settings.OPENAI_BASE_URL
            )
        elif ptype == "gemini":
            return GeminiProvider(
                api_key=settings.GEMINI_API_KEY,
                model=settings.GEMINI_MODEL
            )
        elif ptype == "ollama":
            return OllamaProvider(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL
            )
        else:
            raise ValueError(f"Unknown provider: {ptype}")