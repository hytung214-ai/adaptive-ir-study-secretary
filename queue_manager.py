from __future__ import annotations

from typing import Any

from memory import MemoryStore


class PendingQueue:
    VALID_STATUSES = {"pending", "updated", "ignored", "postponed"}

    def __init__(self, memory: MemoryStore) -> None:
        self.memory = memory

    def add_idea(self, idea: str) -> dict[str, Any]:
        return self.memory.add_pending_idea(idea)

    def list_pending(self) -> list[dict[str, Any]]:
        return [
            item
            for item in self.memory.load_pending_ideas()
            if item.get("status") == "pending"
        ]

    def list_all(self) -> list[dict[str, Any]]:
        return self.memory.load_pending_ideas()

    def mark(self, item_id: str, status: str) -> bool:
        if status not in self.VALID_STATUSES:
            return False
        items = self.memory.load_pending_ideas()
        found = False
        for item in items:
            if item.get("id") == item_id:
                item["status"] = status
                found = True
                break
        if found:
            self.memory.save_pending_ideas(items)
        return found
