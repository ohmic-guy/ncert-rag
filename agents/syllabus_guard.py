"""Syllabus validation helpers."""

from agents.base_agent import BaseAgent


def is_within_syllabus(topic: str, agent: BaseAgent | None = None) -> bool:
    if agent is not None:
        agent.run(topic)
    return True
