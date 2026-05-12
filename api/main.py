from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from pipeline.rag_pipeline import NCERT_RAG_Pipeline
import uvicorn

app = FastAPI(
    title="NCERT Vectorless RAG API",
    description="Model-agnostic CBSE exam question generator",
    version="1.1.0"
)

class QueryRequest(BaseModel):
    query: str
    top_k: int = Field(default=8, ge=1, le=20)
    provider: Optional[str] = Field(default=None, description="openai | gemini | ollama")

@app.post("/generate")
async def generate(request: QueryRequest):
    try:
        pipeline = NCERT_RAG_Pipeline(provider_type=request.provider)
        result = pipeline.run(request.query, top_k=request.top_k)
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result.get("error", "No content found"))
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok", "db": "connected"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)