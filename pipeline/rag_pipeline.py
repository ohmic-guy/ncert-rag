import json
import agentscope
from config.settings import settings
from core.llm_provider import ProviderFactory
from agents.query_analyzer import QueryAnalyzer
from agents.retriever import VectorlessRetriever
from agents.question_generator import QuestionGenerator
from agents.syllabus_guard import SyllabusGuard

class NCERT_RAG_Pipeline:
    def __init__(self, provider_type: str = None):
        # Initialize Agentscope (still used for message/agent orchestration)
        agentscope.init()
        
        # Create the model-agnostic provider
        self.provider = ProviderFactory.create(provider_type)
        print(f"[Pipeline] Using LLM provider: {self.provider.name}")
        
        # Inject provider into every agent
        self.analyzer = QueryAnalyzer("QueryAnalyzer", self.provider)
        self.retriever = VectorlessRetriever()
        self.generator = QuestionGenerator("QuestionGenerator", self.provider)
        self.guard = SyllabusGuard("SyllabusGuard", self.provider)
    
    def run(self, user_query: str, top_k: int = None) -> dict:
        top_k = top_k or settings.DEFAULT_TOP_K
        
        # 1. Parse query
        filters = self.analyzer.analyze(user_query)
        
        # 2. Retrieve (vectorless)
        chunks = self.retriever.retrieve(filters, top_k=top_k)
        if not chunks:
            return {
                "success": False,
                "error": "No relevant NCERT content found. Check ingestion or query.",
                "filters": filters
            }
        
        # 3. Generate questions
        gen_result = self.generator.generate(chunks, filters)
        
        # 4. Syllabus guard
        review = self.guard.review(gen_result, chunks)
        
        output = {
            "success": True,
            "query": user_query,
            "llm_provider": self.provider.name,
            "filters": filters,
            "retrieval": {
                "chunks_found": len(chunks),
                "sources": [
                    {
                        "chapter": c.get("chapter_name"),
                        "topic": c.get("topic"),
                        "page": c.get("page_no"),
                        "preview": c.get("text", "")[:150]
                    } for c in chunks
                ]
            },
            "questions": gen_result,
            "review": review
        }
        
        if review.get("status") == "REJECTED":
            output["warning"] = "SyllabusGuard flagged issues. Review before use."
        
        return output
    
    def generate_paper(self, user_query: str, output_path: str = None) -> str:
        result = self.run(user_query)
        formatted = json.dumps(result, indent=2, default=str)
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(formatted)
        return formatted