"""Retrieval-augmented question answering over a folder of Markdown files.

Retrieval uses TF-IDF with word n-grams, so the whole project runs offline with no
API key. If ANTHROPIC_API_KEY is set, the retrieved passages are sent to Claude to
write a grounded, cited answer. Otherwise the best passage is returned as-is.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

HEADING = re.compile(r"^(#{1,3})\s+(.*)$")


@dataclass(frozen=True)
class Chunk:
    source: str
    heading: str
    text: str


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


def _split_sections(text: str, default_heading: str) -> list[tuple[str, str]]:
    """Split Markdown into (heading, body) sections."""
    sections: list[tuple[str, list[str]]] = [(default_heading, [])]
    for line in text.splitlines():
        m = HEADING.match(line)
        if m:
            sections.append((m.group(2).strip(), []))
        else:
            sections[-1][1].append(line)
    return [(h, "\n".join(body).strip()) for h, body in sections if "".join(body).strip()]


def _pack_paragraphs(body: str, max_words: int) -> list[str]:
    """Group paragraphs into chunks of at most ~max_words words."""
    chunks: list[str] = []
    current: list[str] = []
    count = 0
    for para in re.split(r"\n\s*\n", body):
        words = len(para.split())
        if current and count + words > max_words:
            chunks.append("\n\n".join(current))
            current, count = [], 0
        current.append(para.strip())
        count += words
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def load_chunks(docs_dir: str | Path, max_words: int = 120) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(Path(docs_dir).glob("**/*.md")):
        text = path.read_text(encoding="utf-8")
        for heading, body in _split_sections(text, path.stem):
            for piece in _pack_paragraphs(body, max_words):
                chunks.append(Chunk(source=path.name, heading=heading, text=piece))
    return chunks


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        if not chunks:
            raise ValueError("No documents found. Add .md files to the docs folder.")
        self.chunks = chunks
        self._vec = TfidfVectorizer(
            lowercase=True, stop_words="english", ngram_range=(1, 2), sublinear_tf=True
        )
        # Index heading + text so headings help retrieval.
        self._matrix = self._vec.fit_transform(f"{c.heading}. {c.text}" for c in chunks)

    @classmethod
    def from_dir(cls, docs_dir: str | Path, max_words: int = 120) -> "Retriever":
        return cls(load_chunks(docs_dir, max_words))

    def search(self, query: str, k: int = 3) -> list[Hit]:
        q = self._vec.transform([query])
        scores = linear_kernel(q, self._matrix).ravel()
        order = scores.argsort()[::-1][:k]
        return [Hit(self.chunks[i], float(scores[i])) for i in order if scores[i] > 0]


SYSTEM_PROMPT = (
    "You answer questions using ONLY the numbered context passages. "
    "Cite passages like [1] after each claim. If the passages do not contain the answer, "
    "say you could not find it in the documents. Keep answers under 120 words."
)


def _claude_answer(question: str, hits: list[Hit]) -> str:
    import anthropic  # imported lazily so the app runs without the SDK/key

    context = "\n\n".join(
        f"[{i}] ({h.chunk.source} - {h.chunk.heading})\n{h.chunk.text}" for i, h in enumerate(hits, 1)
    )
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5"),
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
    )
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()


def answer(question: str, retriever: Retriever, k: int = 3) -> dict:
    hits = retriever.search(question, k)
    sources = [
        {"n": i, "source": h.chunk.source, "heading": h.chunk.heading,
         "score": round(h.score, 3), "text": h.chunk.text}
        for i, h in enumerate(hits, 1)
    ]
    if not hits:
        return {"answer": "I couldn't find that in the documents.", "mode": "no-match", "sources": []}
    if os.getenv("ANTHROPIC_API_KEY"):
        try:
            return {"answer": _claude_answer(question, hits), "mode": "claude", "sources": sources}
        except Exception as exc:  # network, quota, bad key: degrade gracefully
            return {"answer": hits[0].chunk.text, "mode": f"extractive (LLM unavailable: {type(exc).__name__})",
                    "sources": sources}
    return {"answer": hits[0].chunk.text, "mode": "extractive", "sources": sources}
