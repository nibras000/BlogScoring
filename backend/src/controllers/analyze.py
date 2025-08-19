# src/controllers/analyze.py
from fastapi import APIRouter, Depends
from ..security import verify_api_key
from ..schemas import AnalyzeBlogsRequest, AnalyzeBlogsResponse, BlogAnalysis
from ..services import nlp
from ..services.llm import chat

router = APIRouter(prefix="/api", tags=["analyze"])

@router.post("/analyze-blogs", response_model=AnalyzeBlogsResponse, dependencies=[Depends(verify_api_key)])
def analyze_blogs(req: AnalyzeBlogsRequest):
    results = []
    # Example: Use local NLP + light LLM for better keyword phrasing (optional)
    for post in req.posts:
        sentiment = nlp.simple_sentiment(post)
        topics = nlp.extract_topics(post, top_k=5)
        # Light LLM to turn topics into keyword suggestions (optional)
        # after you compute `topics = nlp.extract_topics(post, top_k=5)`
        llm_out = chat([
            {"role": "system", "content": "You are an SEO assistant. Given topics, propose concise keyword phrases."},
            {"role": "user", "content": f"Topics: {topics}. Return 5 concise keyword phrases."}
        ])

        content = (llm_out or {}).get("content", "") or ""
        suggestions = [s.strip("•- ") for s in content.split("\n") if s.strip()][:5]

        # Fallback: if in mock mode or parsing failed, synthesize suggestions from topics
        if not suggestions or (llm_out or {}).get("model") == "mock":
            suggestions = [f"{t} tips" for t in topics][:5] or ["getting started", "beginner guide", "workflow basics", "best practices", "quick checklist"]

        
        
        results.append(BlogAnalysis(sentiment=sentiment, key_topics=topics, keyword_suggestions=suggestions))
    return AnalyzeBlogsResponse(results=results)
