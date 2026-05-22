from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


@dataclass
class EmbeddingConfig:
    provider: str = "ollama"
    model: str = "bge-m3:latest"
    base_url: str = "http://localhost:11434"
    timeout: int = 120
    max_chars: int = 200


class EmbeddingClient:
    def __init__(self, config: EmbeddingConfig | None = None) -> None:
        self.config = config or EmbeddingConfig()

    def embed(self, text: str) -> list[float]:
        if self.config.provider != "ollama":
            raise RuntimeError(f"Unsupported embedding provider: {self.config.provider}")
        normalized = normalize_embedding_text(text, self.config.max_chars)
        if not normalized:
            raise RuntimeError("Cannot embed empty text.")
        return self._embed_ollama(normalized)

    def _embed_ollama(self, text: str) -> list[float]:
        # Newer Ollama versions support /api/embed with `input`.
        try:
            response = self._post_json(
                "/api/embed",
                {"model": self.config.model, "input": text},
            )
            embeddings = response.get("embeddings", [])
            if embeddings and isinstance(embeddings[0], list):
                return [float(value) for value in embeddings[0]]
        except RuntimeError:
            pass

        # Older Ollama versions support /api/embeddings with `prompt`.
        response = self._post_json(
            "/api/embeddings",
            {"model": self.config.model, "prompt": text},
        )
        embedding = response.get("embedding")
        if not isinstance(embedding, list):
            raise RuntimeError("Ollama embedding response did not include an embedding.")
        return [float(value) for value in embedding]

    def _post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.config.base_url.rstrip('/')}{path}"
        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.config.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Ollama embedding API HTTP {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Could not reach Ollama embedding API: {exc.reason}") from exc
        except ValueError as exc:
            raise RuntimeError(f"Invalid Ollama embedding base URL: {self.config.base_url}") from exc


def normalize_embedding_text(text: str, max_chars: int) -> str:
    text = re.sub(r"\A---\n.*?\n---\n\n?", " ", text, flags=re.DOTALL)
    tokens = re.findall(r"[0-9A-Za-z]+|[\u4e00-\u9fff]+", text)
    seen: set[str] = set()
    deduped: list[str] = []
    for token in tokens:
        key = token.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(key)
    normalized = " ".join(deduped)
    return normalized[:max_chars]
