from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any


class MemoryStore:
    def __init__(self, memory_dir: str = "memory") -> None:
        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.pending_ideas_path = self.memory_dir / "pending_ideas.json"
        self.unresolved_questions_path = self.memory_dir / "unresolved_questions.json"
        self.review_state_path = self.memory_dir / "review_state.json"
        self._ensure_json_file(self.pending_ideas_path, [])
        self._ensure_json_file(self.unresolved_questions_path, [])
        self._ensure_json_file(self.review_state_path, {})

    def add_pending_idea(self, idea: str) -> dict[str, Any]:
        items = self.load_pending_ideas()
        item = {
            "id": self._next_id("idea", items),
            "created_at": self._now(),
            "idea": idea,
            "related_note": self.suggest_related_note(idea),
            "related_concepts": [],
            "source": "user_feedback",
            "status": "pending",
            "priority": "normal",
        }
        items.append(item)
        self._write_json(self.pending_ideas_path, items)
        return item

    def load_pending_ideas(self) -> list[dict[str, Any]]:
        return self._read_json(self.pending_ideas_path, [])

    def save_pending_ideas(self, items: list[dict[str, Any]]) -> None:
        self._write_json(self.pending_ideas_path, items)

    def add_unresolved_question(self, question: str) -> dict[str, Any]:
        items = self._read_json(self.unresolved_questions_path, [])
        item = {
            "id": self._next_id("question", items),
            "question": question,
            "related_note": self.suggest_related_note(question),
            "related_concepts": [],
            "status": "unresolved",
            "created_at": self._now(date_only=True),
            "next_action": "review with notes and sources",
        }
        items.append(item)
        self._write_json(self.unresolved_questions_path, items)
        return item

    def load_unresolved_questions(self) -> list[dict[str, Any]]:
        return self._read_json(self.unresolved_questions_path, [])

    @staticmethod
    def suggest_related_note(text: str) -> str:
        lowered = text.lower()
        if "rag" in lowered:
            return "notes/rag.md"
        if "agent" in lowered:
            return "notes/agent.md"
        if "embedding" in lowered:
            return "notes/embedding.md"
        return "notes/"

    @staticmethod
    def _now(date_only: bool = False) -> str:
        fmt = "%Y-%m-%d" if date_only else "%Y-%m-%d %H:%M"
        return datetime.now().strftime(fmt)

    @staticmethod
    def _next_id(prefix: str, items: list[dict[str, Any]]) -> str:
        return f"{prefix}_{len(items) + 1:03d}"

    @staticmethod
    def _ensure_json_file(path: Path, default: Any) -> None:
        if not path.exists():
            path.write_text(json.dumps(default, indent=2), encoding="utf-8")

    @staticmethod
    def _read_json(path: Path, default: Any) -> Any:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return default

    @staticmethod
    def _write_json(path: Path, data: Any) -> None:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
