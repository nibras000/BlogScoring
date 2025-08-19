from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from ..security import verify_api_key
from ..services import nlp, scoring
try:
    from ..agent.memory import get_corpus_keywords
except Exception:
    def get_corpus_keywords(): return []

router = APIRouter(prefix="/api", tags=["guardian"])

class ReviewRequest(BaseModel):
    draft_text: str
    user_profile: Optional[Dict[str, Any]] = None
    pre_publish: bool = False

class ReviewResponse(BaseModel):
    scores: Dict[str, float]
    topics: List[str]
    tags: List[str]
    keyword_suggestions: List[str]
    flags: List[Dict[str, Any]]
    recommended_edits: List[str]
    allow_publish: bool

@router.post("/guardian/review", response_model=ReviewResponse,
             dependencies=[Depends(verify_api_key)])
def guardian_review(req: ReviewRequest):
    draft = req.draft_text
    profile = req.user_profile or {}
    topics = nlp.extract_topics(draft, top_k=7)
    tags = [t.title() for t in topics[:5]]

    corpus = get_corpus_keywords() or topics
    read = scoring.readability_component(draft, target=profile.get("reading_level", "general"))
    rel = scoring.keyword_relevance_component(draft, corpus)
    userp = scoring.user_profile_component(topics, profile.get("preferred_topics", []))
    overall = scoring.overall_score(read, rel, userp)

    risky_terms = ["confidential", "patient", "bank account", "ssn", "defamation", "guarantee", "illegal"]
    flags = [{"type": "sensitive_term", "term": t} for t in risky_terms if t in draft.lower()]

    keyword_suggestions = [f"{t} checklist" for t in topics[:3]] + [f"{t} guide" for t in topics[3:6]]

    edits = []
    if read < 55: edits.append("Simplify sentences (≤20 words) and reduce jargon.")
    if rel < 60:  edits.append("Add top keywords to the title/lead and H2s.")
    if userp < 60 and profile.get("preferred_topics"): edits.append("Add a section linking to preferred topics.")

    allow = (not req.pre_publish) or (overall >= 70 and not flags)

    return ReviewResponse(
        scores={"readability": round(read,2), "relevance": round(rel,2),
                "user_profile": round(userp,2), "overall": overall},
        topics=topics, tags=tags,
        keyword_suggestions=keyword_suggestions,
        flags=flags, recommended_edits=edits,
        allow_publish=allow
    )
