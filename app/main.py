from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .rag import Retriever, answer

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = Path(os.getenv("DOCS_DIR", ROOT / "docs"))
STATIC = Path(__file__).resolve().parent / "static"

app = FastAPI(title="RAG Chatbot", version="1.0.0")
retriever = Retriever.from_dir(DOCS_DIR)


class Ask(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    k: int = Field(default=3, ge=1, le=6)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "chunks": len(retriever.chunks),
            "llm": "claude" if os.getenv("ANTHROPIC_API_KEY") else "extractive"}


@app.post("/api/ask")
def ask(body: Ask) -> dict:
    return answer(body.question, retriever, body.k)


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")
