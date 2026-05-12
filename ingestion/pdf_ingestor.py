import fitz
import re
from collections import Counter
from pathlib import Path
from db.mongo_client import db_client
from utils.text_utils import clean_text

class PDFIngestor:
    def __init__(self):
        self.collection = db_client.get_collection()
        self.stopwords = {
            'this','that','with','from','they','have','been','were','are','and',
            'for','the','then','than','thus','such','each','which','their','them',
            'these','those','when','where','what','how','who','why','will','would',
            'should','could','can','may','might','must','shall','there','their','also'
        }
    
    def extract_keywords(self, text: str, top_n: int = 12) -> list:
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        filtered = [w for w in words if w not in self.stopwords]
        most_common = Counter(filtered).most_common(top_n * 2)
        return [w for w, c in most_common if c >= 1][:top_n]
    
    def detect_chapter_topic(self, lines: list) -> tuple:
        chapter = "Unknown"
        topic = "Unknown"
        for line in lines[:15]:
            line = line.strip()
            if re.match(r'^\d{1,2}\s+[A-Z][a-zA-Z\s\-]+$', line) and len(line) < 80:
                chapter = line
            elif line.isupper() and 4 < len(line) < 60 and not line.startswith('FIGURE'):
                topic = line
        return chapter, topic
    
    def ingest(self, pdf_path: str, class_num: int, subject: str, book_name: str):
        doc = fitz.open(pdf_path)
        current_chapter = "Unknown"
        current_topic = "Unknown"
        chapter_no = 0
        inserted = 0
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()
            if not text or not text.strip():
                continue
            
            lines = text.split('\n')
            detected_ch, detected_tp = self.detect_chapter_topic(lines)
            if detected_ch != "Unknown":
                current_chapter = detected_ch
                match = re.match(r'^(\d{1,2})', current_chapter)
                if match:
                    chapter_no = int(match.group(1))
            if detected_tp != "Unknown":
                current_topic = detected_tp
            
            text = clean_text(text)
            raw_paras = re.split(r'\n\s*\n', text)
            
            for para in raw_paras:
                para = para.strip()
                if len(para) < 100:
                    continue
                
                keywords = self.extract_keywords(para)
                
                doc_obj = {
                    "class": class_num,
                    "subject": subject,
                    "book_name": book_name,
                    "chapter_no": chapter_no,
                    "chapter_name": current_chapter,
                    "topic": current_topic,
                    "subtopic": "",
                    "content_type": "theory",
                    "text": para,
                    "keywords": keywords,
                    "page_no": page_num + 1,
                    "difficulty_hint": "medium"
                }
                self.collection.insert_one(doc_obj)
                inserted += 1
        
        doc.close()
        print(f"[Ingestor] Inserted {inserted} chunks from {pdf_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 5:
        print("Usage: python -m ingestion.pdf_ingestor <pdf_path> <class> <subject> <book_name>")
        sys.exit(1)
    
    ingestor = PDFIngestor()
    ingestor.ingest(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4])