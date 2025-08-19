# src/controllers/recommend.py
from fastapi import APIRouter, Depends
from typing import List
from ..security import verify_api_key
from ..schemas import RecommendKeywordsRequest, RecommendKeywordsResponse, Suggestion
from ..services.llm import chat
from ..services import nlp, scoring
from ..agent.memory import get_corpus_keywords

router = APIRouter(prefix="/api", tags=["recommend"])

@router.post("/recommend-keywords", response_model=RecommendKeywordsResponse, dependencies=[Depends(verify_api_key)])
def recommend_keywords(req: RecommendKeywordsRequest):
    draft = req.draft_text
    cursor = req.cursor_context or ""
    user_prof = req.user_profile or {}
    preferred = user_prof.preferred_topics if hasattr(user_prof, "preferred_topics") else []

    # Pull learned keywords from prior /analyze-blogs runs
    corpus_keywords = get_corpus_keywords()

    # Prompt engineered for token efficiency: pass only compact context
    sys = "You suggest the next few words/phrases to improve SEO and flow. Respond as a bullet list of short phrases."
    usr = f"Draft (trimmed): {draft[-1500:]}\nCursor: {cursor[-200:]}\nKnown corpus keywords: {corpus_keywords[:20]}"
    llm = chat([
        {"role":"system","content": sys},
        {"role":"user","content": usr}
    ])
    lines = [l.strip("•- ") for l in llm["content"].split("\n") if l.strip()]
    suggestions: List[Suggestion] = [Suggestion(phrase=l, rank=1.0 - i*0.05) for i, l in enumerate(lines[:8])]

    # Scores (0-100)
    read = scoring.readability_component(draft, target=getattr(user_prof, "reading_level", "general"))
    rel = scoring.keyword_relevance_component(draft, corpus_keywords)
    userp = scoring.user_profile_component(nlp.extract_topics(draft), preferred)
    overall = scoring.overall_score(read, rel, userp)

    return RecommendKeywordsResponse(
        suggestions=suggestions,
        readability_score=round(read, 2),
        relevance_score=round(rel, 2),
        overall_score=overall,
        estimated_token_usage=llm.get("usage", {})
    )
