"""Measure retrieval quality: does the right source document appear in the top results?

Usage:  python -m eval.run_eval [--docs docs] [--k 3] [--min-hit3 0.8]
Exits with status 1 if hit@3 falls below --min-hit3, so CI catches regressions.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.rag import Retriever

ROOT = Path(__file__).resolve().parent.parent


def evaluate(retriever: Retriever, questions: list[dict], k: int = 3) -> dict:
    hit1 = hitk = 0
    rr = 0.0
    misses = []
    for item in questions:
        hits = retriever.search(item["question"], k)
        sources = [h.chunk.source for h in hits]
        rank = sources.index(item["source"]) + 1 if item["source"] in sources else None
        if rank == 1:
            hit1 += 1
        if rank is not None:
            hitk += 1
            rr += 1 / rank
        else:
            misses.append({"question": item["question"], "expected": item["source"], "got": sources})
    n = len(questions)
    return {"n": n, "hit@1": hit1 / n, f"hit@{k}": hitk / n, "mrr": rr / n, "misses": misses}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", default=str(ROOT / "docs"))
    ap.add_argument("--questions", default=str(ROOT / "eval" / "questions.json"))
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--min-hit3", type=float, default=0.8)
    args = ap.parse_args()

    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    result = evaluate(Retriever.from_dir(args.docs), questions, args.k)
    key = f"hit@{args.k}"
    print(f"questions : {result['n']}")
    print(f"hit@1     : {result['hit@1']:.2%}")
    print(f"{key:<10}: {result[key]:.2%}")
    print(f"MRR       : {result['mrr']:.3f}")
    for m in result["misses"]:
        print(f"MISS: {m['question']!r} expected {m['expected']}, got {m['got']}")
    return 0 if result[key] >= args.min_hit3 else 1


if __name__ == "__main__":
    sys.exit(main())
