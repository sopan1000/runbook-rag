# Runbook RAG

Ask questions about incident runbooks and get an answer that cites the section it came from.

```
python ask.py "why do containers exit with code 137?"
```

## How it works

1. **Chunking:** each `##` section of a Markdown runbook is one chunk. Long sections are split into overlapping windows.
2. **Retrieval:** BM25 (keywords) and character n-gram TF-IDF, merged with reciprocal rank fusion. With a Gemini key, BM25 is fused with `gemini-embedding-2` semantic search instead.
3. **Answer:** with a key, Gemini writes an answer from the retrieved passages only, with citations, and is told to say when they do not cover the question. Without a key, the best passage is quoted.

## Run it

```
pip install -r requirements.txt
python ask.py "one kafka partition is far behind"    # offline, no key needed
export GEMINI_API_KEY=...                            # optional: semantic search and generated answers
python ask.py "CI is frozen, what do I do?"
python -m pytest
```

## Retrieval scores (offline)

`python evaluate.py`, 16 hand-written questions over 24 chunks:

| Retriever | hit@1 | hit@3 | MRR |
|---|---|---|---|
| BM25 | 0.56 | 0.81 | 0.69 |
| Character TF-IDF | 0.38 | 0.81 | 0.61 |
| Hybrid (rank fusion) | 0.56 | 0.81 | 0.71 |

## Limitations

- The runbooks are short sample documents written for this project, not production data.
- 16 questions is a small set, so treat differences of a few points as noise.
- Offline retrieval matches words, not meaning, so paraphrased questions often miss.
- The Gemini path is tested with a fake client only; it has no scores here yet. Run `python evaluate.py gemini` with a key to measure it.
