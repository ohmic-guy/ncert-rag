import argparse
import json
from pipeline.rag_pipeline import NCERT_RAG_Pipeline

def main():
    parser = argparse.ArgumentParser(description="NCERT Vectorless RAG CLI")
    parser.add_argument("query", help="Natural language query")
    parser.add_argument("--top-k", type=int, default=8, help="Number of chunks to retrieve")
    parser.add_argument("--provider", "-p", choices=["openai", "gemini", "ollama", "openai-compatible"],
                       help="Override LLM provider from .env")
    parser.add_argument("--output", "-o", help="Output JSON file path")
    args = parser.parse_args()
    
    print("[CLI] Initializing pipeline...")
    pipeline = NCERT_RAG_Pipeline(provider_type=args.provider)
    
    print(f"[CLI] Running query: {args.query}")
    result = pipeline.run(args.query, top_k=args.top_k)
    
    print(json.dumps(result, indent=2, default=str))
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, default=str)
        print(f"[CLI] Saved to {args.output}")

if __name__ == "__main__":
    main()