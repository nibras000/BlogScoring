
# LawVriksh GenAI Assignment — REPORT 

**Author:** Muhammed Nibras
**Date:** _<2025-08-19>_

This is an report emphasizing a requirements trace, crisp API specs, and an operational runbook. It covers **Assignment 1** implementation and a refined **Assignment 2** proposal.

---

## 1) Executive Summary

- **What I built:** A FastAPI backend with two core endpoints (`/api/analyze-blogs`, `/api/recommend-keywords`), an agentic loop using LangGraph, and a Vite/React frontend that calls the APIs via `x-api-key`.  
- **Why it matters:** Authors get real‑time, token‑efficient keyword suggestions and quality scores; editors can add the “Guardian” gate to nudge drafts above a baseline quality.  
- **Key property:** Runs **without paid credits** via an LLM **mock fallback** (`DISABLE_OPENAI=true`), ensuring reliable evaluation.

---

## 2) Requirements Traceability (Assignment 1)

| Requirement | What I did | Where |
|---|---|---|
| Build two endpoints | `POST /api/analyze-blogs` returns per‑post sentiment, topics, and keyword suggestions. | `backend/src/controllers/analyze.py` |
|  | `POST /api/recommend-keywords` returns ranked keyword suggestions + scores + token usage. | `backend/src/controllers/recommend.py` |
| Secure endpoints | API key header `x-api-key` validated server‑side. | `backend/src/security.py`; `.env.example` |
| Agentic workflow (LangGraph) | Periodic review of evolving draft: analyze → suggest → usage. | `backend/src/agent/graph.py` |
| LLM choice & prompt efficiency | OpenAI SDK with compact prompts; **mock fallback** in quota/rate limits. | `backend/src/services/llm.py` |
| Scoring 0–100 | Readability, relevance, user‑profile, combined to overall (0–100). | `backend/src/services/scoring.py` |
| Token usage | Returned in response (0 in mock mode). | `llm.chat()` return value |
| Deliverables | Code in `/src`, Postman collection + env, and this report. | repo root, `/postman` |

---

## 3) System Architecture

```
Frontend (Vite/React/TS)
  └─ src/services/api.ts → uses VITE_API_BASE_URL + VITE_API_KEY (x-api-key)

Backend (FastAPI)
  ├─ src/app.py (CORS, /health, router includes)
  ├─ src/controllers/
  │   ├─ analyze.py             : POST /api/analyze-blogs
  │   ├─ recommend.py           : POST /api/recommend-keywords
  │   └─ guardian.py (bonus)    : POST /api/guardian/review
  ├─ src/services/
  │   ├─ llm.py                 : OpenAI wrapper + mock fallback + backoff
  │   ├─ nlp.py                 : topics/keywords/sentiment (lightweight)
  │   └─ scoring.py             : 0–100 scoring components
  └─ src/agent/
      ├─ graph.py               : LangGraph nodes
      └─ memory.py              : learned corpus keywords
```

**CORS:** configured via `.env:ALLOWED_ORIGINS` (defaults include Vite dev).  
**Auth:** gateway key with `x-api-key`—keeps the OpenAI key server‑side.

---

## 4) API Specifications

### 4.1 POST `/api/analyze-blogs`

- **Body**
```json
{
  "posts": ["string", "string", "..."]
}
```
- **200 Response**
```json
{
  "results": [
    {
      "sentiment": {"polarity": 0.25, "subjectivity": 0.4},
      "key_topics": ["contract", "workflow", "compliance"],
      "keyword_suggestions": ["contract checklist", "workflow guide", "compliance best practices"]
    }
  ],
  "token_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "model": "mock"}
}
```
- **Errors**: 401 (bad `x-api-key`), 422 (bad body), 500 (unexpected—but guarded by mock fallback).

### 4.2 POST `/api/recommend-keywords`

- **Body**
```json
{
  "draft_text": "string",
  "cursor_context": "string (optional)",
  "user_profile": {
    "preferred_topics": ["legal ai", "compliance"],
    "reading_level": "general"
  }
}
```
- **200 Response**
```json
{
  "suggestions": [
    {"phrase":"legal ai drafting","rank":1},
    {"phrase":"case law research","rank":2}
  ],
  "readability_score": 72.3,
  "relevance_score": 69.8,
  "overall_score": 71.2,
  "estimated_token_usage": {"prompt_tokens":0,"completion_tokens":0,"total_tokens":0,"model":"mock"}
}
```

---

## 5) Agentic Workflow (LangGraph)

**Nodes & edges**
- `analyze` → compute readability & topics; set quality in state.
- `suggest` → call recommender (LLM or mock) with corpus keywords from memory; return suggestions + usage.

**Retry/backoff**
- `tenacity` with exponential backoff (up to 3).  
- On 429 (insufficient_quota) or any API error, fallback to mock suggestions.  
- Frontend can poll periodically while the user types to simulate “live” assistance.

---

## 6) Scoring Formula (0–100)

- **Readability (R):** Flesch reading ease aligned to profile target (`basic:80`, `general:60`, `expert:40`), inverted by distance → 0–100.  
- **Relevance (K):** semantic overlap with corpus keywords + light frequency bonus → 0–100.  
- **User profile (U):** topic overlap with `preferred_topics` → 0–100.  
- **Overall:** `0.4*R + 0.4*K + 0.2*U`.

**Why this works:** makes improvements visible to authors (shorter sentences boost R; adding top keywords boosts K; aligning with audience boosts U).

---

## 7) Prompt & Token Efficiency

- **Prompt trimming**: send only recent 1–2k characters of the draft.  
- **Compact roles**: minimal system+user messages with explicit output rules.  
- **Heuristics-first:** in mock mode, return determinate phrases; zero tokens consumed.  
- **Usage reporting:** return token counts from the provider when enabled.

---

## 8) Security & Privacy

- **x-api-key** gates every endpoint.  
- **OpenAI key stays server‑side**—never shipped to the browser.  
- **Data minimization**: prompts pass excerpts, not entire documents, and omit PII.  
- **CORS**: restricted to the FE origin via `.env`.

---

## 9) Runbook (Local)

### Backend
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# copy .env from .env.example and set:
# API_KEY=<random>
# DISABLE_OPENAI=true  # demo without credits
python -m uvicorn src.app:app --reload --host 127.0.0.1 --port 8000 --env-file .env
```

### Frontend
```bash
cd frontend
npm install
# copy .env.local from sample and set:
# VITE_API_BASE_URL=http://127.0.0.1:8000
# VITE_API_KEY=<same as API_KEY>
npm run dev
```

### Postman
- Import `/postman/GenAI-Agent.collection.postman.json` and environment.
- Set `base_url` and `api_key`, then send the 3 requests.

---

## 10) Troubleshooting Cheat Sheet

- **401 Unauthorized** → `x-api-key` mismatch. Copy exact `API_KEY` from backend `.env`.  
- **ECONNREFUSED** → backend not running or wrong port; verify `/docs`.  
- **429 insufficient_quota** → enable mock mode `DISABLE_OPENAI=true`.  
- **CORS error** → ensure `ALLOWED_ORIGINS` includes `http://localhost:5173`.  
- **Frontend blank** → console import error: add missing named exports in `src/services/api.ts` (stubs for `getUserProfile`, `saveDraft`, `publishBlog`, `getAllBlogs`, `getBlog`, etc.).

---

## 11) Assignment 2 — Editorial Guardian Agent (Refined)

**Purpose:** Pre‑publish control: block risky/low‑quality posts and propose targeted edits.

**API (bonus mock)**
- `POST /api/guardian/review` → returns `{scores, topics, tags, keyword_suggestions, flags, recommended_edits, allow_publish}`.

**Gating logic (defaults)**
- `allow_publish = true` iff `overall ≥ 70` AND `flags == []`.  
- Flags include sensitive terms (e.g., “confidential”, “SSN”, “guarantee”, “illegal”); extendable via rules.

**Expected impact**
- 40–60% less editor time on routine checks; higher consistency; faster publish cycles.

**Risks & mitigations**
- Over‑blocking → editor override + per‑category thresholds.  
- False positives → show matched evidence; add “mark as safe”.  
- Cost/latency → run heuristics by default; enable LLM when available.

> **Optional second concept:** *Comment Moderation Copilot* that triages toxicity/spam and learns from human decisions—can be delivered as a future agent using the same scaffolding.

---

## 12) Environment Templates

**backend/.env.example**
```
API_KEY=change-me
OPENAI_API_KEY=sk-xxxxx
MODEL_NAME=gpt-4o-mini
ALLOWED_ORIGINS=["http://localhost:5173"]
DISABLE_OPENAI=true
```

**frontend/.env.local.sample**
```
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_API_KEY=change-me
```

---

## 13) Verification Artifacts

- **Swagger:** `/docs` shows the two core endpoints (+ guardian if included).
- **Postman:** 200 OK for analyze, recommend, guardian (screenshots recommended).
- **Frontend:** visible suggestions and scores after pressing the UI buttons; Network tab shows `x-api-key` and 200 responses.

---

## 14) Future Roadmap

- Persistence for reviews & decisions; analytics dashboard for quality trends.  
- Replace heuristic fallback with compact LLM prompts when credits are available; add cost caps.  
- Topic taxonomy management UI, per‑category thresholds, and role‑based overrides.
