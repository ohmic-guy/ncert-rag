import json
import re
from agentscope.message import Msg
from agents.base_agent import ModelAgnosticAgent

class QueryAnalyzer(ModelAgnosticAgent):
    SYS_PROMPT = """You are a strict query parser for NCERT exam paper generation.
Extract exactly these fields from the user's request:
- class: integer (8, 9, or 10)
- subject: string (Science, Maths, Social Science, English, Hindi)
- chapter: string (chapter name or topic, empty if not specified)
- topic: string (specific topic, empty if not specified)
- question_type: string (MCQ, Short Answer, Long Answer, Fill in the Blanks, True/False, Assertion-Reason, Mixed)
- difficulty: string (Easy, Medium, Hard, Mixed)
- marks: string (1, 2, 3, 5, or Mixed)
- num_questions: integer (default 10)

Return ONLY a valid JSON object. No markdown fences, no explanation."""

    def __init__(self, name: str, provider):
        super().__init__(name=name, provider=provider, sys_prompt=self.SYS_PROMPT)
    
    def analyze(self, query: str) -> dict:
        msg = Msg(name="user", role="user", content=query)
        response = self.reply(msg)
        return self._parse_response(response.content, query)
    
    def _parse_response(self, text: str, original_query: str) -> dict:
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        
        try:
            return json.loads(text.strip())
        except json.JSONDecodeError:
            return self._fallback_parse(original_query)
    
    def _fallback_parse(self, query: str) -> dict:
        q = query.lower()
        class_match = re.search(r'class\s*(\d+)', q)
        subject_match = re.search(r'(science|maths|mathematics|social science|english|hindi)', q)
        num_match = re.search(r'(\d+)\s*(?:questions|mcqs|qs|q)', q)
        marks_match = re.search(r'(\d+)\s*mark', q)
        
        q_type = "Mixed"
        if "mcq" in q or "multiple choice" in q:
            q_type = "MCQ"
        elif "short" in q:
            q_type = "Short Answer"
        elif "long" in q:
            q_type = "Long Answer"
        elif "assertion" in q:
            q_type = "Assertion-Reason"
        elif "fill" in q:
            q_type = "Fill in the Blanks"
        elif "true" in q or "false" in q:
            q_type = "True/False"
        
        diff = "Mixed"
        if "easy" in q:
            diff = "Easy"
        elif "medium" in q:
            diff = "Medium"
        elif "hard" in q or "difficult" in q:
            diff = "Hard"
        
        return {
            "class": int(class_match.group(1)) if class_match else 10,
            "subject": (subject_match.group(1).capitalize() if subject_match else "Science"),
            "chapter": "",
            "topic": "",
            "question_type": q_type,
            "difficulty": diff,
            "marks": marks_match.group(1) if marks_match else "Mixed",
            "num_questions": int(num_match.group(1)) if num_match else 10
        }