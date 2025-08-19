# src/security.py
from fastapi import Header, HTTPException, status
import os

API_KEY = os.getenv("API_KEY", "change-me")

async def verify_api_key(x_api_key: str = Header(None)):
    if not x_api_key or x_api_key != API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
