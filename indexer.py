from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from embedding_client import EmbeddingClient


SUPPORTED_SUFFIXES = {".md", ".txt", ".json"}


@dataclass
class DocumentChunk:
    source_type: str
    file_path: str
    chunk_id: str
    content: str
    tokens: list[str]
    char_grams: list[str]
    embedding: list[float] | None = None

    @property
    def reference(self) -> str:
        return f"{self.file_path}#{self.chunk_id}"


class DocumentIndexer:
    def __init__(
        self,
        layers: dict[str, str | Path | list[str | Path]] | None = None,
        index_path: str | Path = "index/vector_index.json",
        chunk_chars: int = 900,
        retrieval_mode: str = "keyword",
        embedding_client: EmbeddingClient | None = None,
    ) -> None:
        self.layers = layers or {
            "note": Path("notes"),
            "source_material": Path("sources"),
            "memory": Path("memory"),
        }
        self.index_path = Path(index_path)
        self.chunk_chars = chunk_chars
        self.retrieval_mode = retrieval_mode
        self.embedding_client = embedding_client
        self.last_warning: str | None = None

    def build(self) -> list[DocumentChunk]:
        chunks: list[DocumentChunk] = []
        for source_type, roots in self.layers.items():
            for root in normalize_roots(roots):
                chunks.extend(self._load_layer(source_type, root))

        if self.retrieval_mode == "local_embedding" and self.embedding_client:
            self._add_embeddings(chunks)

        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": 2,
            "retrieval": self.retrieval_mode,
            "embedding_model": getattr(getattr(self.embedding_client, "config", None), "model", None),
            "warning": self.last_warning,
            "chunks": [asdict(chunk) for chunk in chunks],
        }
        self.index_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return chunks

    def _add_embeddings(self, chunks: list[DocumentChunk]) -> None:
        failures: list[str] = []
        for chunk in chunks:
            try:
                chunk.embedding = self.embedding_client.embed(chunk.content)
            except RuntimeError as exc:
                chunk.embedding = None
                failures.append(f"{chunk.reference}: {exc}")
        if failures:
            self.last_warning = (
                f"Embedding skipped for {len(failures)} chunk(s); keyword fallback remains enabled."
            )

    def load_or_build(self) -> list[DocumentChunk]:
        if not self.index_path.exists():
            return self.build()

        try:
            payload = json.loads(self.index_path.read_text(encoding="utf-8"))
            chunks = payload.get("chunks", [])
            return [DocumentChunk(**chunk) for chunk in chunks]
        except (json.JSONDecodeError, TypeError):
            return self.build()

    def _load_layer(self, source_type: str, root: Path) -> list[DocumentChunk]:
        if not root.exists():
            return []

        chunks: list[DocumentChunk] = []
        for path in sorted(root.rglob("*")):
            if path.suffix.lower() not in SUPPORTED_SUFFIXES:
                continue
            content = self._read_document(path)
            if not content.strip():
                continue
            for index, chunk_text in enumerate(self.chunk_text(content), start=1):
                chunks.append(
                    DocumentChunk(
                        source_type=source_type,
                        file_path=path.as_posix(),
                        chunk_id=f"chunk_{index:03d}",
                        content=chunk_text,
                        tokens=tokenize(chunk_text),
                        char_grams=char_grams(chunk_text),
                    )
                )
        return chunks

    @staticmethod
    def _read_document(path: Path) -> str:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if path.suffix.lower() == ".json":
            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                return text
            if data in ({}, []):
                return ""
            return json.dumps(data, ensure_ascii=False, indent=2)
        return text

    def chunk_text(self, content: str) -> list[str]:
        paragraphs = [part.strip() for part in content.split("\n\n") if part.strip()]
        chunks: list[str] = []
        current = ""

        for paragraph in paragraphs:
            if len(paragraph) > self.chunk_chars:
                if current:
                    chunks.append(current)
                    current = ""
                chunks.extend(split_long_text(paragraph, self.chunk_chars))
                continue

            next_text = f"{current}\n\n{paragraph}".strip()
            if len(next_text) > self.chunk_chars and current:
                chunks.append(current)
                current = paragraph
            else:
                current = next_text

        if current:
            chunks.append(current)
        return chunks or [content[: self.chunk_chars]]


def tokenize(text: str) -> list[str]:
    lowered = text.lower()
    english_terms = re.findall(r"[a-z0-9][a-z0-9_\-]*", lowered)
    chinese_terms = re.findall(r"[\u4e00-\u9fff]+", text)
    tokens = english_terms + chinese_terms
    for term in chinese_terms:
        tokens.extend(char_grams(term, min_n=2, max_n=4))
    return sorted(set(tokens))


def char_grams(text: str, min_n: int = 2, max_n: int = 4) -> list[str]:
    compact = re.sub(r"\s+", "", text.lower())
    grams: set[str] = set()
    for size in range(min_n, max_n + 1):
        if len(compact) < size:
            continue
        grams.update(compact[index : index + size] for index in range(len(compact) - size + 1))
    return sorted(grams)


def split_long_text(text: str, max_chars: int) -> list[str]:
    return [text[index : index + max_chars] for index in range(0, len(text), max_chars)]


def chunk_from_dict(data: dict[str, Any]) -> DocumentChunk:
    return DocumentChunk(**data)


def normalize_roots(roots: str | Path | list[str | Path]) -> list[Path]:
    if isinstance(roots, list):
        return [Path(root) for root in roots]
    return [Path(roots)]
