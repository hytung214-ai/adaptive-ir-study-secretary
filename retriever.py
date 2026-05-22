from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math

from embedding_client import EmbeddingClient
from indexer import DocumentChunk, DocumentIndexer, char_grams, tokenize


@dataclass
class RetrievalResult:
    source_type: str
    file_path: str
    chunk_id: str
    content: str
    score: float

    @property
    def reference(self) -> str:
        return f"{self.file_path}#{self.chunk_id}"


class LayeredRetriever:
    def __init__(
        self,
        layers: dict[str, str | Path | list[str | Path]] | None = None,
        index_path: str | Path = "index/vector_index.json",
        retrieval_mode: str = "keyword",
        embedding_client: EmbeddingClient | None = None,
    ) -> None:
        self.retrieval_mode = retrieval_mode
        self.embedding_client = embedding_client
        self.indexer = DocumentIndexer(
            layers=layers,
            index_path=index_path,
            retrieval_mode=retrieval_mode,
            embedding_client=embedding_client,
        )

    def build_index(self) -> int:
        return len(self.indexer.build())

    def retrieve(self, query: str, limit_per_layer: int = 2) -> list[RetrievalResult]:
        chunks = self.indexer.load_or_build()
        query_tokens = set(tokenize(query))
        query_grams = set(char_grams(query))
        query_embedding = self._query_embedding(query, chunks)

        results: list[RetrievalResult] = []
        for source_type in self.indexer.layers:
            layer_chunks = [chunk for chunk in chunks if chunk.source_type == source_type]
            layer_results = self._rank_layer(
                layer_chunks,
                query,
                query_tokens,
                query_grams,
                query_embedding,
                limit_per_layer,
            )
            results.extend(layer_results)

        return sorted(results, key=lambda item: item.score, reverse=True)

    def _rank_layer(
        self,
        chunks: list[DocumentChunk],
        query: str,
        query_tokens: set[str],
        query_grams: set[str],
        query_embedding: list[float] | None,
        limit: int,
    ) -> list[RetrievalResult]:
        scored: list[RetrievalResult] = []
        for chunk in chunks:
            score = self._score(query, query_tokens, query_grams, query_embedding, chunk)
            if score <= 0:
                continue
            scored.append(
                RetrievalResult(
                    source_type=chunk.source_type,
                    file_path=chunk.file_path,
                    chunk_id=chunk.chunk_id,
                    content=chunk.content,
                    score=score,
                )
            )
        return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]

    def _score(
        self,
        query: str,
        query_tokens: set[str],
        query_grams: set[str],
        query_embedding: list[float] | None,
        chunk: DocumentChunk,
    ) -> float:
        if not query.strip():
            return 0.0

        if query_embedding and chunk.embedding:
            semantic_score = cosine_similarity(query_embedding, chunk.embedding)
            if semantic_score > 0:
                return semantic_score

        chunk_tokens = set(chunk.tokens)
        chunk_grams = set(chunk.char_grams)

        token_score = 0.0
        if query_tokens:
            token_matches = query_tokens & chunk_tokens
            token_score = len(token_matches) / len(query_tokens)

        gram_score = 0.0
        if query_grams:
            gram_matches = query_grams & chunk_grams
            gram_score = len(gram_matches) / len(query_grams)

        phrase_bonus = 0.2 if query.lower() in chunk.content.lower() else 0.0
        return (token_score * 0.75) + (gram_score * 0.25) + phrase_bonus

    def _query_embedding(
        self,
        query: str,
        chunks: list[DocumentChunk],
    ) -> list[float] | None:
        if self.retrieval_mode != "local_embedding" or not self.embedding_client:
            return None
        if not any(chunk.embedding for chunk in chunks):
            return None
        try:
            return self.embedding_client.embed(query)
        except RuntimeError:
            return None


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right) or not left:
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)
