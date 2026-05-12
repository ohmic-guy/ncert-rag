"""Question generation helpers."""

from agents.base_agent import BaseAgent


def generate_follow_up_questions(answer: str, agent: BaseAgent | None = None) -> list[str]:
    if agent is not None:
        agent.run(answer)
    return []
