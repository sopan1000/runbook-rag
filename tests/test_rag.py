from types import SimpleNamespace

import pytest

from rag.answer import NOT_FOUND, build_prompt, extractive_answer, generate_answer
from rag.chunking import chunk_markdown, load_corpus
from rag.retrieval import BM25, build, shares_keywords

CHUNKS = load_corpus("data/runbooks")
TEXTS = [c.searchable for c in CHUNKS]


class FakeClient:
    """Stands in for the Gemini client so tests run without a key or network."""

    def __init__(self):
        self.models = self

    def embed_content(self, model, contents):
        values = [1.0 + contents.lower().count(w) for w in ("kafka", "disk", "memory")]
        return SimpleNamespace(embeddings=[SimpleNamespace(values=values)])

    def generate_content(self, model, contents):
        return SimpleNamespace(text=" grounded answer [1] ")


def test_one_chunk_per_section():
    chunks = chunk_markdown("d", "# Title\n## A\nalpha\n## B\nbeta")
    assert [(c.title, c.section, c.text) for c in chunks] == [("Title", "A", "alpha"), ("Title", "B", "beta")]


def test_long_sections_overlap():
    words = " ".join(str(i) for i in range(10))
    chunks = chunk_markdown("d", f"## A\n{words}", size=6, overlap=2)
    assert [c.text for c in chunks] == ["0 1 2 3 4 5", "4 5 6 7 8 9"]


def test_bad_overlap_is_rejected():
    with pytest.raises(ValueError):
        chunk_markdown("d", "text", size=5, overlap=5)


def test_bm25_finds_the_right_runbook():
    index, _ = BM25(TEXTS).search("exit code 137")[0]
    assert CHUNKS[index].doc == "memory-leak"


@pytest.mark.parametrize("name", ["bm25", "tfidf", "hybrid"])
def test_nonsense_query_returns_nothing(name):
    assert build(name, TEXTS).search("qqqq zzzz") == []


def test_gemini_path_with_fake_client():
    assert build("gemini", TEXTS, FakeClient()).search("kafka lag")


def test_answers_and_prompt():
    assert extractive_answer([]) == NOT_FOUND
    assert generate_answer("q", []) == NOT_FOUND
    assert generate_answer("q", CHUNKS[:1], FakeClient()) == "grounded answer [1]"
    assert "[1] (" in build_prompt("q", CHUNKS[:1])


def test_off_topic_question_is_refused_offline():
    assert not shares_keywords("how do I bake a cake?", TEXTS)
    assert shares_keywords("kafka consumer lag", TEXTS)
