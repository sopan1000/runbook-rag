"""Split Markdown runbooks into one chunk per section."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    doc: str
    title: str
    section: str
    text: str

    @property
    def source(self) -> str:
        return f"{self.doc}#{self.section}"

    @property
    def searchable(self) -> str:
        return f"{self.title}. {self.section}. {self.text}"


def _windows(words: list[str], size: int, overlap: int):
    step = size - overlap
    for start in range(0, max(len(words) - overlap, 1), step):
        yield " ".join(words[start:start + size])


def chunk_markdown(doc: str, markdown: str, size: int = 120, overlap: int = 20) -> list[Chunk]:
    """One chunk per `##` section; long sections become overlapping windows."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be at least 0 and smaller than size")
    title, section, buffer, chunks = doc, "Overview", [], []

    def flush():
        words = " ".join(buffer).split()
        if words:
            chunks.extend(Chunk(doc, title, section, w) for w in _windows(words, size, overlap))
        buffer.clear()

    for line in markdown.splitlines():
        if line.startswith("## "):
            flush()
            section = line[3:].strip()
        elif line.startswith("# "):
            title = line[2:].strip()
        else:
            buffer.append(line)
    flush()
    return chunks


def load_corpus(folder: str | Path) -> list[Chunk]:
    chunks = []
    for path in sorted(Path(folder).glob("*.md")):
        chunks.extend(chunk_markdown(path.stem, path.read_text(encoding="utf-8")))
    if not chunks:
        raise ValueError(f"no Markdown content found in {folder}")
    return chunks
