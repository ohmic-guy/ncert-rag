"""FastAPI application entrypoint."""

from fastapi import FastAPI

from pipeline.rag_pipeline import run_pipeline

app = FastAPI(title="NCERT RAG API")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/query")
def query(payload: dict) -> dict:
    return run_pipeline(payload.get("query", ""))
