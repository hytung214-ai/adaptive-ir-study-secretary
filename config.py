from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class AppConfig:
    vault_path: str | None
    notes_paths: list[str]
    sources_paths: list[str]
    memory_path: str
    index_path: str
    backups_path: str
    retrieval_mode: str
    embedding_provider: str
    embedding_model: str
    embedding_base_url: str
    embedding_max_chars: int

    @classmethod
    def default(cls) -> "AppConfig":
        return cls(
            vault_path=None,
            notes_paths=["notes"],
            sources_paths=["sources"],
            memory_path="memory",
            index_path="index/vector_index.json",
            backups_path="backups",
            retrieval_mode="local_embedding",
            embedding_provider="ollama",
            embedding_model="bge-m3:latest",
            embedding_base_url="http://localhost:11434",
            embedding_max_chars=200,
        )

    @classmethod
    def load(cls, path: str | Path = "config.json") -> "AppConfig":
        config_path = Path(path)
        if not config_path.exists():
            return cls.default()
        data = json.loads(config_path.read_text(encoding="utf-8"))
        default = cls.default()
        return cls(
            vault_path=data.get("vault_path", default.vault_path),
            notes_paths=list(data.get("notes_paths", default.notes_paths)),
            sources_paths=list(data.get("sources_paths", default.sources_paths)),
            memory_path=data.get("memory_path", default.memory_path),
            index_path=data.get("index_path", default.index_path),
            backups_path=data.get("backups_path", default.backups_path),
            retrieval_mode=data.get("retrieval_mode", default.retrieval_mode),
            embedding_provider=data.get("embedding_provider", default.embedding_provider),
            embedding_model=data.get("embedding_model", default.embedding_model),
            embedding_base_url=data.get("embedding_base_url", default.embedding_base_url),
            embedding_max_chars=data.get("embedding_max_chars", default.embedding_max_chars),
        )

    def layers(self) -> dict[str, list[Path]]:
        return {
            "note": [resolve_path(path, self.vault_path) for path in self.notes_paths],
            "source_material": [
                resolve_path(path, self.vault_path) for path in self.sources_paths
            ],
            "memory": [resolve_path(self.memory_path, self.vault_path)],
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "vault_path": self.vault_path,
            "notes_paths": self.notes_paths,
            "sources_paths": self.sources_paths,
            "memory_path": self.memory_path,
            "index_path": self.index_path,
            "backups_path": self.backups_path,
            "retrieval_mode": self.retrieval_mode,
            "embedding_provider": self.embedding_provider,
            "embedding_model": self.embedding_model,
            "embedding_base_url": self.embedding_base_url,
            "embedding_max_chars": self.embedding_max_chars,
        }


def resolve_path(path: str | Path, vault_path: str | None = None) -> Path:
    candidate = Path(path)
    if candidate.is_absolute() or not vault_path:
        return candidate
    return Path(vault_path) / candidate
