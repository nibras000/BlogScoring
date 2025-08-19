# src/schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class AnalyzeBlogsRequest(BaseModel):
    posts: List[str] = Field(..., description="Array of existing blog texts")

class BlogAnalysis(BaseModel):
    sentiment: Dict[str, float]  # e.g., {"polarity": 0.42, "subjectivity": 0.6}
    key_topics: List[str]
    keyword_suggestions: List[str]

class AnalyzeBlogsResponse(BaseModel):
    results: List[BlogAnalysis]
    token_usage: Optional[Dict[str, Any]] = None  # per response totals

class UserProfile(BaseModel):
    preferred_topics: Optional[List[str]] = []
    reading_level: Optional[str] = "general"  # e.g., "basic", "general", "expert"

class RecommendKeywordsRequest(BaseModel):
    draft_text: str
    cursor_context: Optional[str] = None
    user_profile: Optional[UserProfile] = None

class Suggestion(BaseModel):
    phrase: str
    rank: float
    rationale: Optional[str] = None

class RecommendKeywordsResponse(BaseModel):
    suggestions: List[Suggestion]
    readability_score: float  # your 0–100 score
    relevance_score: float    # your 0–100 score
    overall_score: float      # 0–100 per spec
    estimated_token_usage: Dict[str, Any]  # counts + $ if you compute
