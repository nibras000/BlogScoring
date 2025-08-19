# src/app.py
import os, json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .controllers import analyze, recommend
from dotenv import load_dotenv
load_dotenv()  # must be before importing controllers that import llm

app = FastAPI(title="GenAI Agentic Blog API")

origins = json.loads(os.getenv("ALLOWED_ORIGINS", '["*"]'))
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins, allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"]
)

app.include_router(analyze.router)
app.include_router(recommend.router)
from .controllers import analyze, recommend, guardian  # ← add guardian

app.include_router(guardian.router)  # ← add this line

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/dev/debug-key")
def _dbg():
    import os
    k = os.getenv("API_KEY", "")
    return {"len": len(k), "last6": k[-6:]}
