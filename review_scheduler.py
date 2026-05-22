from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from adapters.markdown_note_store import MarkdownNoteStore


@dataclass
class ReviewCard:
    path: str
    title: str
    next_review: str
    familiarity: int
    difficulty: int
    importance: int


class ReviewScheduler:
    def __init__(self, notes_dir: str = "notes") -> None:
        self.note_store = MarkdownNoteStore(notes_dir)

    def due_cards(self, today: date | None = None, limit: int = 3) -> list[ReviewCard]:
        today = today or date.today()
        cards: list[ReviewCard] = []
        for path in self.note_store.list_notes():
            content = self.note_store.read_note(path)
            metadata = self.note_store.parse_metadata(content)
            next_review = str(metadata.get("next_review", ""))
            if not next_review:
                continue
            try:
                review_date = date.fromisoformat(next_review)
            except ValueError:
                continue
            if review_date <= today:
                cards.append(card_from_metadata(path, metadata))
        cards.sort(key=lambda card: (card.next_review, -card.importance, card.familiarity))
        return cards[:limit]

    def next_review_date(
        self,
        review_count: int,
        familiarity: int,
        significant_update: bool = False,
    ) -> str:
        intervals = [1, 3, 7, 14, 30]
        index = min(max(review_count, 0), len(intervals) - 1)
        days = intervals[index]
        if familiarity <= 2:
            days = max(1, days - 1)
        if familiarity >= 4:
            days += 3
        if significant_update:
            days = 1
        return (date.today() + timedelta(days=days)).isoformat()


def card_from_metadata(path: Path, metadata: dict[str, Any]) -> ReviewCard:
    return ReviewCard(
        path=path.as_posix(),
        title=str(metadata.get("title") or path.stem),
        next_review=str(metadata.get("next_review") or ""),
        familiarity=to_int(metadata.get("familiarity"), 3),
        difficulty=to_int(metadata.get("difficulty"), 3),
        importance=to_int(metadata.get("importance"), 3),
    )


def to_int(value: Any, default: int) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default
