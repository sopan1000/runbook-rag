"""Score retrievers on data/eval.jsonl:  python evaluate.py bm25 tfidf hybrid"""
import json
import sys
from pathlib import Path

from rag.chunking import load_corpus
from rag.retrieval import build


def evaluate(name: str, chunks, cases) -> dict:
    retriever = build(name, [c.searchable for c in chunks])
    hit1 = hit3 = reciprocal = 0
    for case in cases:
        ranked = [chunks[i] for i, _ in retriever.search(case["question"])]
        rank = next((r for r, c in enumerate(ranked, 1)
                     if (c.doc, c.section) == (case["doc"], case["section"])), None)
        if rank:
            hit1 += rank == 1
            hit3 += rank <= 3
            reciprocal += 1 / rank
    n = len(cases)
    return {"hit@1": hit1 / n, "hit@3": hit3 / n, "mrr": reciprocal / n}


if __name__ == "__main__":
    chunks = load_corpus("data/runbooks")
    cases = [json.loads(line) for line in Path("data/eval.jsonl").read_text().splitlines()]
    print(f"{len(cases)} questions, {len(chunks)} chunks")
    for name in sys.argv[1:] or ["bm25", "tfidf", "hybrid"]:
        print(f"{name:8}" + "  ".join(f"{k} {v:.2f}" for k, v in evaluate(name, chunks, cases).items()))
