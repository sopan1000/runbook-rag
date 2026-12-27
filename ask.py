"""Ask a question:  python ask.py "why do containers exit with 137?" """
import argparse
import os

from rag.answer import extractive_answer, generate_answer
from rag.chunking import load_corpus
from rag.retrieval import build, shares_keywords


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--docs", default="data/runbooks")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--retriever", choices=["bm25", "tfidf", "hybrid", "gemini"])
    args = parser.parse_args()

    online = bool(os.environ.get("GEMINI_API_KEY"))
    chunks = load_corpus(args.docs)
    texts = [c.searchable for c in chunks]
    retriever = build(args.retriever or ("gemini" if online else "hybrid"), texts)
    found = [chunks[i] for i, _ in retriever.search(args.question)[:args.top_k]]
    if not online and not shares_keywords(args.question, texts):
        found = []

    print(generate_answer(args.question, found) if online else extractive_answer(found))
    if found:
        print("\nSources:")
        for number, chunk in enumerate(found, 1):
            print(f"  [{number}] {chunk.source}")


if __name__ == "__main__":
    main()
