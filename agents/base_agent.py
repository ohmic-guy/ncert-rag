"""Shared agent base with LLM provider injection."""

from dataclasses import dataclass

from core.llm_provider import LLMProvider


@dataclass
class BaseAgent:
    llm_provider: LLMProvider

    def run(self, prompt: str) -> str:
        return self.llm_provider.generate(prompt)
