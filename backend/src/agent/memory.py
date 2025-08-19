# src/agent/memory.py
from typing import List
_corpus_keywords: List[str] = []

def update_corpus_keywords(keywords: List[str]):
    global _corpus_keywords
    # dedup + cap
    seen = set(_corpus_keywords)
    for k in keywords:
        if k not in seen:
            _corpus_keywords.append(k)
            seen.add(k)
    _corpus_keywords = _corpus_keywords[:500]

def get_corpus_keywords() -> List[str]:
    return _corpus_keywords
