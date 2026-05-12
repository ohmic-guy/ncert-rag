import re
from typing import List, Dict
from db.mongo_client import db_client

class VectorlessRetriever:
    def __init__(self):
        self.collection = db_client.get_collection()
    
    def retrieve(self, filters: dict, top_k: int = 8) -> List[Dict]:
        class_num = int(filters.get("class", 10))
        subject = filters.get("subject", "Science")
        chapter = filters.get("chapter", "")
        topic = filters.get("topic", "")
        
        match_stage = {
            "class": class_num,
            "subject": re.compile(f"^{re.escape(subject)}$", re.IGNORECASE)
        }
        
        or_conditions = []
        if chapter:
            or_conditions.extend([
                {"chapter_name": re.compile(re.escape(chapter), re.IGNORECASE)},
                {"topic": re.compile(re.escape(chapter), re.IGNORECASE)}
            ])
        if topic:
            or_conditions.append({"topic": re.compile(re.escape(topic), re.IGNORECASE)})
            or_conditions.append({"keywords": re.compile(re.escape(topic), re.IGNORECASE)})
        
        if or_conditions:
            match_stage["$or"] = or_conditions
        
        results = []
        query_str = f"{topic} {chapter}".strip()
        
        if query_str:
            try:
                text_query = {"$text": {"$search": query_str}}
                text_query.update(match_stage)
                cursor = self.collection.find(
                    text_query,
                    {"score": {"$meta": "textScore"}}
                ).sort([("score", {"$meta": "textScore"})]).limit(top_k * 2)
                results.extend(list(cursor))
            except Exception as e:
                print(f"[Retriever] Text search warning: {e}")
        
        if len(results) < top_k and query_str:
            words = [w for w in query_str.lower().split() if len(w) > 3]
            if words:
                existing_ids = {r["_id"] for r in results}
                regex_list = [re.compile(w, re.IGNORECASE) for w in words]
                fallback = {
                    **match_stage,
                    "$or": [
                        {"keywords": {"$in": regex_list}},
                        {"text": {"$in": regex_list}}
                    ]
                }
                for doc in self.collection.find(fallback).limit(top_k * 2):
                    if doc["_id"] not in existing_ids:
                        results.append(doc)
        
        if len(results) < top_k:
            existing_ids = {r["_id"] for r in results}
            for doc in self.collection.find(match_stage).limit(top_k * 3):
                if doc["_id"] not in existing_ids:
                    results.append(doc)
        
        query_keywords = set(query_str.lower().split()) if query_str else set()
        
        def rank_score(doc):
            score = 0
            if "score" in doc:
                score += doc["score"] * 3
            
            doc_kw = set(k.lower() for k in doc.get("keywords", []))
            overlap = len(query_keywords & doc_kw)
            score += overlap * 2
            
            ch_name = doc.get("chapter_name", "").lower()
            doc_topic = doc.get("topic", "").lower()
            
            if chapter and chapter.lower() in ch_name:
                score += 5
            if topic and topic.lower() in doc_topic:
                score += 5
            
            return score
        
        results.sort(key=rank_score, reverse=True)
        return results[:top_k]