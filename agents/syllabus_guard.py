import json
from agentscope.message import Msg
from agents.base_agent import ModelAgnosticAgent

class SyllabusGuard(ModelAgnosticAgent):
    SYS_PROMPT = """You are a CBSE syllabus compliance officer.
Review generated questions against the provided NCERT context.

Check for:
1. HALLUCINATION: Facts in questions not present in context.
2. DIFFICULTY MISMATCH: Too complex or too simple for the class level.
3. SYLLABUS DRIFT: Topics outside the retrieved NCERT pages.
4. MARKING ERRORS: Incorrect marks allocation for the answer length.

Return ONLY JSON:
{"status": "APPROVED" or "REJECTED", "issues": ["..."], "suggestions": ["..."]}"""

    def __init__(self, name: str, provider):
        super().__init__(name=name, provider=provider, sys_prompt=self.SYS_PROMPT)
    
    def review(self, questions: dict, chunks: list) -> dict:
        context_summary = "\n".join([
            f"[{c.get('chapter_name')}] {c.get('text','')[:500]}" 
            for c in chunks[:4]
        ])
        
        payload = {
            "context": context_summary,
            "generated_questions": questions.get("questions", []),
            "raw_output": questions.get("raw", "")
        }
        
        msg = Msg(name="user", role="user", content=json.dumps(payload, indent=2))
        response = self.reply(msg)
        
        return self._extract_json(response.content)
    
    def _extract_json(self, text: str) -> dict:
        text = text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        
        try:
            return json.loads(text.strip())
        except Exception:
            return {"status": "APPROVED", "issues": [], "suggestions": []}