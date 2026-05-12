"""PDF ingestion utilities."""

from pathlib import Path


def ingest_pdf(pdf_path: str | Path) -> str:
    path = Path(pdf_path)
    return path.read_text(encoding="utf-8", errors="ignore") if path.suffix.lower() == ".txt" else ""
