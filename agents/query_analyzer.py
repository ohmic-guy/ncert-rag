"""Query analysis helpers."""

from agents.base_agent import BaseAgent


def analyze_query(query: str, agent: BaseAgent | None = None) -> dict:
    if agent is not None:
        agent.run(query)
    return {"query": query.strip(), "needs_retrieval": True}
