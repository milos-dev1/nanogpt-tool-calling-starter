"""FastAPI application for the NanoGPT tool-calling lesson."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.clients.nanogpt import NanoGPTClient, NanoGPTError
from app.config import get_settings
from app.schemas import ChatRequest, ChatResponse
from app.services.agent import run_assistant

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="NanoGPT Tool-Calling Assistant")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def home():
    return (BASE_DIR / "templates" / "index.html").read_text(encoding="utf-8")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    settings = get_settings()
    client = NanoGPTClient(settings.nanogpt_api_key, settings.nanogpt_base_url)
    try:
        result = await run_assistant(client, settings.nanogpt_model, request.message)
    except NanoGPTError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return ChatResponse(**result)
