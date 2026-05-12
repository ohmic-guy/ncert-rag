"""End-to-end RAG pipeline."""

from agents.query_analyzer import analyze_query
from agents.retriever import retrieve_documents


def run_pipeline(query: str) -> dict:
    analysis = analyze_query(query)
    documents = retrieve_documents(query)
    return {"analysis": analysis, "documents": documents}
