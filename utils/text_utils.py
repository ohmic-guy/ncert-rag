import re

def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F\u0900-\u097F]+', ' ', text)
    return text.strip()

def extract_sentences(text: str) -> list:
    return [s.strip() for s in re.split(r'[.!?]\s+', text) if len(s.strip()) > 20]