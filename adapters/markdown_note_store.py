from __future__ import annotations

import re
from pathlib import Path

from note_store import NoteStore


class MarkdownNoteStore(NoteStore):
    def __init__(self, root: str = "notes") -> None:
        self.root = Path(root)

    def list_notes(self) -> list[Path]:
        if not self.root.exists():
            return []
        return sorted(self.root.rglob("*.md"))

    def read_note(self, path: str | Path) -> str:
        return Path(path).read_text(encoding="utf-8")

    def write_note(self, path: str | Path, content: str) -> None:
        Path(path).write_text(content, encoding="utf-8")

    def parse_metadata(self, content: str) -> dict[str, object]:
        if not content.startswith("---\n"):
            return {}
        end = content.find("\n---", 4)
        if end == -1:
            return {}
        metadata: dict[str, object] = {}
        current_key: str | None = None
        for line in content[4:end].splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("- ") and current_key:
                metadata.setdefault(current_key, [])
                value = stripped[2:].strip()
                if isinstance(metadata[current_key], list):
                    metadata[current_key].append(value)
                continue
            if ":" in line:
                key, value = line.split(":", 1)
                current_key = key.strip()
                value = value.strip()
                if value == "":
                    metadata[current_key] = []
                elif value == "[]":
                    metadata[current_key] = []
                else:
                    metadata[current_key] = value
        return metadata

    def extract_links(self, content: str) -> list[str]:
        return re.findall(r"\[\[([^\]]+)\]\]", content)
