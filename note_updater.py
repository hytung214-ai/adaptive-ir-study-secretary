from __future__ import annotations

import difflib
from datetime import date
from pathlib import Path
from typing import Any

from backup_manager import BackupManager


class NoteUpdater:
    def __init__(self, backup_manager: BackupManager | None = None) -> None:
        self.backup_manager = backup_manager or BackupManager()

    def find_pending_item(
        self,
        item_id: str,
        items: list[dict[str, Any]],
    ) -> dict[str, Any] | None:
        for item in items:
            if item.get("id") == item_id:
                return item
        return None

    def propose_update_for_idea(self, item: dict[str, Any]) -> tuple[Path, str, str, str]:
        note_path = Path(item.get("related_note") or "notes/agent.md")
        if not note_path.suffix:
            note_path = note_path / "inbox.md"
        if not note_path.exists():
            original = default_note_content(note_path)
        else:
            original = note_path.read_text(encoding="utf-8")

        updated = self.propose_update(original, item)
        diff = self.diff(note_path, original, updated)
        return note_path, original, updated, diff

    def propose_update(self, note_content: str, item: dict[str, Any]) -> str:
        idea = item.get("idea", "").strip()
        idea_id = item.get("id", "idea")
        today = date.today().isoformat()
        addition = (
            "\n\n## Pending idea updates\n\n"
            f"- {today} [{idea_id}] {idea}\n"
        )
        if "## Pending idea updates" in note_content:
            return note_content.rstrip() + f"\n- {today} [{idea_id}] {idea}\n"
        return note_content.rstrip() + addition

    def apply_update(self, note_path: Path, updated_content: str) -> Path:
        note_path.parent.mkdir(parents=True, exist_ok=True)
        backup_path = self.backup_manager.backup_note(note_path) if note_path.exists() else None
        note_path.write_text(updated_content, encoding="utf-8")
        return backup_path or note_path

    @staticmethod
    def diff(note_path: Path, original: str, updated: str) -> str:
        return "\n".join(
            difflib.unified_diff(
                original.splitlines(),
                updated.splitlines(),
                fromfile=f"{note_path} (current)",
                tofile=f"{note_path} (proposed)",
                lineterm="",
            )
        )


def default_note_content(note_path: Path) -> str:
    title = note_path.stem.replace("-", " ").replace("_", " ").title()
    today = date.today().isoformat()
    return (
        "---\n"
        f"title: {title}\n"
        f"created: {today}\n"
        f"updated: {today}\n"
        f"last_reviewed: {today}\n"
        "familiarity: 1\n"
        "difficulty: 3\n"
        "importance: 3\n"
        "review_count: 0\n"
        f"next_review: {today}\n"
        "tags: []\n"
        "---\n\n"
        f"# {title}\n"
    )
