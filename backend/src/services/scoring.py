# src/services/scoring.py
from typing import List, Optional, Dict
import textstat
from .embeddings import similarity

def normalize_0_100(x, lo, hi):
    x = max(lo, min(hi, x))
    return 100.0 * (x - lo) / (hi - lo) if hi > lo else 0.0

def readability_component(text: str, target: str = "general") -> float:
    # Flesch Reading Ease: higher is simpler; typical 30-100 range
    fre = textstat.flesch_reading_ease(text)
    # Map based on audience
    desired = {"basic": 80, "general": 60, "expert": 40}.get(target, 60)
    # score high if close to desired
    gap = abs(fre - desired)  # smaller better
    # invert gap: 0 gap -> 100, 40 gap -> 0 (tune as needed)
    return max(0.0, 100.0 - (gap * 2.5))

def keyword_relevance_component(draft: str, corpus_keywords: List[str]) -> float:
    # semantic similarity (avg top-5) + frequency bonus
    if not corpus_keywords:
        return 50.0
    sims = sorted([similarity(draft, k) for k in corpus_keywords], reverse=True)[:5]
    sim_score = sum(sims)/len(sims) if sims else 0.0  # 0..1
    freq_bonus = min(0.2, sum(draft.lower().count(k) for k in corpus_keywords)/50.0)
    return normalize_0_100(sim_score + freq_bonus, 0.0, 1.2)

def user_profile_component(extracted_topics: List[str], preferred: Optional[List[str]]) -> float:
    if not preferred:
        return 50.0
    overlap = len(set(extracted_topics) & set([p.lower() for p in preferred]))
    return normalize_0_100(overlap, 0, max(3, len(preferred)))

def overall_score(readability: float, relevance: float, user_prof: float) -> float:
    # weights: tuneable, must output 0–100
    return round(0.4*readability + 0.4*relevance + 0.2*user_prof, 2)
