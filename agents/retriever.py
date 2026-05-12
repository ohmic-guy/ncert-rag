"""Retrieval helpers."""

from agents.base_agent import BaseAgent


def retrieve_documents(query: str, agent: BaseAgent | None = None) -> list[str]:
    if agent is not None:
        agent.run(query)
    return []
