"""Text utility helpers."""


def normalize_text(text: str) -> str:
    return " ".join(text.split())
