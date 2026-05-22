from __future__ import annotations

from pathlib import Path


def read_card_content(target: str) -> tuple[str, str] | None:
    path = Path(target)
    if path.exists() and path.is_file():
        return path.as_posix(), path.read_text(encoding="utf-8", errors="ignore")
    if not target.endswith(".md"):
        candidate = Path("notes") / f"{target.lower().replace(' ', '_')}.md"
        if candidate.exists():
            return candidate.as_posix(), candidate.read_text(encoding="utf-8", errors="ignore")
    return None
