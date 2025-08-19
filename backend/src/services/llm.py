# src/services/llm.py
from dotenv import load_dotenv
load_dotenv()
import os, re
from typing import Dict, Any, List
from tenacity import retry, wait_exponential, stop_after_attempt
import tiktoken

# Turn off OpenAI usage when you have no credits or for offline dev
DISABLE_OPENAI = os.getenv("DISABLE_OPENAI", "false").lower() in ("1", "true", "yes")
USE_OPENAI = bool(os.getenv("OPENAI_API_KEY")) and not DISABLE_OPENAI

if USE_OPENAI:
    from openai import OpenAI
    client = OpenAI()  # reads OPENAI_API_KEY from env
    MODEL = os.getenv("MODEL_NAME", "gpt-4o-mini")
else:
    client = None
    MODEL = "mock"

def count_tokens(text: str, model: str | None = None) -> int:
    try:
        enc = tiktoken.encoding_for_model(model or MODEL)
    except Exception:
        enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))

def _mock_from_messages(messages: List[Dict[str, str]]) -> str:
    """
    Heuristic, token-free suggestions when LLM is disabled or rate-limited.
    Looks at the last user message and emits 5 short keyword phrases.
    """
    user = next((m.get("content","") for m in reversed(messages) if m.get("role")=="user"), "")
    words = re.findall(r"[A-Za-z]{4,}", user.lower())
    seen, picked = set(), []
    for w in words:
        if w not in seen:
            seen.add(w)
            picked.append(w)
        if len(picked) >= 8:
            break
    if not picked:
        picked = ["strategy", "guide", "workflow", "checklist", "insights", "best", "practice", "tips"]
    phrases = [
        f"{picked[0]} tips",
        f"{picked[1] if len(picked)>1 else picked[0]} guide",
        f"{picked[2] if len(picked)>2 else picked[0]} workflow",
        f"{picked[3] if len(picked)>3 else picked[0]} checklist",
        f"{picked[4] if len(picked)>4 else picked[0]} best practices",
    ]
    return "\n".join(phrases)

@retry(wait=wait_exponential(multiplier=0.5, min=1, max=4), stop=stop_after_attempt(3))
def chat(messages: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Unified chat call. Uses OpenAI when enabled; otherwise returns mock suggestions.
    Gracefully falls back to mock on 429/insufficient_quota or any API error.
    """
    if not USE_OPENAI:
        return {
            "content": _mock_from_messages(messages),
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "model": MODEL,
        }
    try:
        resp = client.chat.completions.create(model=MODEL, messages=messages)
        content = resp.choices[0].message.content
        usage = {
            "prompt_tokens": resp.usage.prompt_tokens,
            "completion_tokens": resp.usage.completion_tokens,
            "total_tokens": resp.usage.total_tokens,
        }
        return {"content": content, "usage": usage, "model": MODEL}
    except Exception as e:
        # If quota/rate-limit or any API error, degrade to mock instead of 500
        msg = str(e).lower()
        if "insufficient_quota" in msg or "rate" in msg or "429" in msg or "quota" in msg:
            return {
                "content": _mock_from_messages(messages),
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                "model": "mock",
                "note": "fallback_due_to_llm_error",
            }
        raise
