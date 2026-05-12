"""Model abstraction layer."""

from dataclasses import dataclass
from typing import Protocol


class LLMClient(Protocol):
    def generate(self, prompt: str) -> str:
        ...


@dataclass
class LLMProvider:
    client: LLMClient | None = None

    def generate(self, prompt: str) -> str:
        if self.client is None:
            return ""
        return self.client.generate(prompt)
