import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.rag import Retriever, answer, load_chunks
from eval.run_eval import evaluate

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def retriever():
    return Retriever.from_dir(ROOT / "docs")


def test_chunks_have_source_and_heading():
    chunks = load_chunks(ROOT / "docs")
    assert len(chunks) >= 20
    assert all(c.source.endswith(".md") and c.heading and c.text for c in chunks)


def test_retrieves_expected_source(retriever):
    hits = retriever.search("What is the difference between PUT and PATCH?", 3)
    assert hits and hits[0].chunk.source == "rest_api.md"


def test_unrelated_question_returns_no_match(retriever, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = answer("zzzz qqqq xxxx", retriever)
    assert result["mode"] == "no-match" and result["sources"] == []


def test_extractive_mode_without_key(retriever, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    result = answer("How do I undo a pushed commit?", retriever)
    assert result["mode"] == "extractive"
    assert "revert" in result["answer"].lower()


def test_llm_failure_falls_back(retriever, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "invalid-test-key")
    monkeypatch.setattr("app.rag._claude_answer", lambda q, h: (_ for _ in ()).throw(RuntimeError("boom")))
    result = answer("How do I undo a pushed commit?", retriever)
    assert result["mode"].startswith("extractive (LLM unavailable")


def test_empty_docs_dir_rejected(tmp_path):
    with pytest.raises(ValueError):
        Retriever.from_dir(tmp_path)


def test_eval_quality_gate(retriever):
    questions = json.loads((ROOT / "eval" / "questions.json").read_text(encoding="utf-8"))
    assert evaluate(retriever, questions, 3)["hit@3"] >= 0.8


def test_api_endpoints():
    client = TestClient(app)
    assert client.get("/api/health").json()["status"] == "ok"
    r = client.post("/api/ask", json={"question": "What does a Scrum Master do?"})
    assert r.status_code == 200 and r.json()["sources"][0]["source"] == "agile_scrum.md"
    assert client.post("/api/ask", json={"question": "x"}).status_code == 422
    assert client.get("/").status_code == 200
