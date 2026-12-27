"""Retrievers: BM25, TF-IDF character n-grams, Gemini embeddings, and fusion."""
import math
import re
from collections import Counter

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in ENGLISH_STOP_WORDS]


def _rank(scores) -> list[tuple[int, float]]:
    """(index, score) pairs with a positive score, best first."""
    order = np.argsort(-np.asarray(scores), kind="stable")
    return [(int(i), float(scores[i])) for i in order if scores[i] > 0]


class BM25:
    def __init__(self, texts: list[str], k1: float = 1.5, b: float = 0.75):
        docs = [tokenize(t) for t in texts]
        self.k1, self.b = k1, b
        self.counts = [Counter(d) for d in docs]
        self.lengths = [len(d) for d in docs]
        self.average = sum(self.lengths) / len(docs)
        df = Counter(t for d in docs for t in set(d))
        self.idf = {t: math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) for t, n in df.items()}

    def search(self, query: str) -> list[tuple[int, float]]:
        scores = []
        for counts, length in zip(self.counts, self.lengths):
            norm = self.k1 * (1 - self.b + self.b * length / self.average)
            scores.append(sum(
                self.idf[t] * counts[t] * (self.k1 + 1) / (counts[t] + norm)
                for t in tokenize(query) if t in counts))
        return _rank(scores)


class CharTfidf:
    """Character n-grams tolerate typos and word endings. It is not semantic search."""

    def __init__(self, texts: list[str]):
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(texts)

    def search(self, query: str) -> list[tuple[int, float]]:
        return _rank((self.matrix @ self.vectorizer.transform([query]).T).toarray().ravel())


class GeminiDense:
    """Semantic search with Gemini embeddings. Needs GEMINI_API_KEY."""

    def __init__(self, texts: list[str], client=None, model: str = "gemini-embedding-2"):
        if client is None:
            from google import genai
            client = genai.Client()
        self.client, self.model = client, model
        self.matrix = np.array([self._embed(f"title: none | text: {t}") for t in texts])

    def _embed(self, text: str) -> np.ndarray:
        response = self.client.models.embed_content(model=self.model, contents=text)
        vector = np.array(response.embeddings[0].values, dtype=float)
        return vector / np.linalg.norm(vector)

    def search(self, query: str) -> list[tuple[int, float]]:
        return _rank(self.matrix @ self._embed(f"task: question answering | query: {query}"))


class Hybrid:
    """Reciprocal rank fusion: combines rankings without comparing raw scores."""

    def __init__(self, retrievers: list, k: int = 60):
        self.retrievers, self.k = retrievers, k

    def search(self, query: str) -> list[tuple[int, float]]:
        fused = Counter()
        for retriever in self.retrievers:
            for rank, (index, _) in enumerate(retriever.search(query), start=1):
                fused[index] += 1 / (self.k + rank)
        return sorted(fused.items(), key=lambda item: (-item[1], item[0]))


def shares_keywords(query: str, texts: list[str]) -> bool:
    """Offline guard: refuse questions with no meaningful word in the corpus."""
    return bool(BM25(texts).search(query))


def build(name: str, texts: list[str], client=None):
    if name == "bm25":
        return BM25(texts)
    if name == "tfidf":
        return CharTfidf(texts)
    if name == "hybrid":
        return Hybrid([BM25(texts), CharTfidf(texts)])
    if name == "gemini":
        return Hybrid([BM25(texts), GeminiDense(texts, client)])
    raise ValueError(f"unknown retriever: {name}")
