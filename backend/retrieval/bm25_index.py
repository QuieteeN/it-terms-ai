"""Token-based BM25 index over curated IT knowledge entries."""
import re
from typing import Any

def tokenize(text: str) -> list[str]:
    return re.findall(r'[a-zа-яё0-9]+', text.lower())

class BM25Index:
    def __init__(self, entries: list[dict[str,Any]]):
        self.entries=entries
        self.tokens=[tokenize(e['name']+' '+e['name']+' '+e['definition']) for e in entries]
        try:
            from rank_bm25 import BM25Okapi
            self.bm25=BM25Okapi(self.tokens) if self.tokens else None
        except ImportError:
            self.bm25=None  # exact-match fallback, not falsely called BM25

    def search(self, query: str, limit: int = 5) -> list[dict[str,Any]]:
        if not self.entries: return []
        terms=tokenize(query)
        if not terms: return []
        if self.bm25:
            scores=self.bm25.get_scores(terms)
        else:
            scores=[sum(t in tokens for t in terms) for tokens in self.tokens]
        results=[]
        for i, raw in enumerate(scores):
            score=float(raw)
            if tokenize(self.entries[i]['name'])==terms: score+=10
            if score>0:
                results.append({**self.entries[i],'score':score,'retriever':'bm25' if self.bm25 else 'lexical_fallback'})
        return sorted(results,key=lambda x:x['score'],reverse=True)[:limit]
