import json
from agentscope.message import Msg
from agents.base_agent import ModelAgnosticAgent

class QuestionGenerator(ModelAgnosticAgent):
    TEMPLATE = """You are a senior CBSE NCERT exam paper setter with 20 years of experience.
Create exam questions STRICTLY from the provided textbook context. Do NOT use outside knowledge.

EXAM PARAMETERS:
- Class: {class_num}
- Subject: {subject}
- Chapter/Topic: {chapter}
- Question Type: {q_type}
- Difficulty: {difficulty}
- Marks per question: {marks}
- Number of questions: {num}

RETRIEVED NCERT CONTEXT:
{context}

INSTRUCTIONS:
1. Generate exactly {num} questions of type '{q_type}'.
2. Every fact must come from the context above. No hallucination.
3. For MCQs: provide 4 options (A-D) and mark the correct answer clearly.
4. For Short/Long answers: include a marking scheme in [brackets].
5. Language must be appropriate for Class {class_num} students.
6. Label questions Q1, Q2, ...

OUTPUT FORMAT:
Return a JSON array. Each object must have:
- "question": string
- "type": string
- "marks": number
- "options": array of strings (for MCQ only, else empty)
- "answer": string (correct answer or key points)
- "marking_scheme": string (e.g., "[1 mark for correct identification]")

Generate now:"""

    def __init__(self, name: str, provider):
        super().__init__(name=name, provider=provider)
    
    def generate(self, chunks: list, filters: dict) -> dict:
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            header = (
                f"[Source {i}: {chunk.get('chapter_name','Unknown')} - "
                f"{chunk.get('topic','Unknown')} | Page {chunk.get('page_no','N/A')}]"
            )
            text = chunk.get("text", "")[:1200]
            context_parts.append(f"{header}\n{text}")
        
        context = "\n\n---\n\n".join(context_parts)
        
        prompt = self.TEMPLATE.format(
            class_num=filters.get("class", 10),
            subject=filters.get("subject", "Science"),
            chapter=filters.get("chapter", "General") or filters.get("topic", "General"),
            q_type=filters.get("question_type", "MCQ"),
            difficulty=filters.get("difficulty", "Medium"),
            marks=filters.get("marks", "1"),
            num=filters.get("num_questions", 5),
            context=context
        )
        
        msg = Msg(name="user", role="user", content=prompt)
        response = self.reply(msg)
        
        return self._extract_json(response.content)
    
    def _extract_json(self, text: str) -> dict:
        text = text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        
        try:
            parsed = json.loads(text.strip())
            return {"status": "success", "questions": parsed, "raw": text}
        except Exception:
            return {"status": "parse_error", "questions": [], "raw": text}