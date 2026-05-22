from __future__ import annotations

from datetime import date

from memory import MemoryStore
from review_scheduler import ReviewScheduler


class DailyPlanner:
    def __init__(
        self,
        memory: MemoryStore,
        review_scheduler: ReviewScheduler | None = None,
    ) -> None:
        self.memory = memory
        self.review_scheduler = review_scheduler or ReviewScheduler()

    def build_plan(self) -> str:
        pending = self.memory.load_pending_ideas()
        unresolved = self.memory.load_unresolved_questions()
        due_cards = self.review_scheduler.due_cards(limit=3)

        pending_today = [item for item in pending if item.get("status") == "pending"][:2]
        unresolved_today = [
            item for item in unresolved if item.get("status") == "unresolved"
        ][:1]

        lines = [f"Daily study plan for {date.today().isoformat()}"]
        lines.append("")
        lines.append("Review cards:")
        if due_cards:
            for card in due_cards:
                lines.append(
                    f"- {card.title} ({card.path}) "
                    f"familiarity={card.familiarity}, difficulty={card.difficulty}, "
                    f"importance={card.importance}"
                )
        else:
            lines.append("- No review cards due today.")
        lines.append("")
        lines.append("Pending note updates:")
        if pending_today:
            lines.extend(f"- {item['id']}: {item['idea']}" for item in pending_today)
        else:
            lines.append("- No pending ideas.")
        lines.append("")
        lines.append("Unresolved questions:")
        if unresolved_today:
            lines.extend(f"- {item['id']}: {item['question']}" for item in unresolved_today)
        else:
            lines.append("- No unresolved questions.")
        lines.append("")
        lines.append("Suggested new concept:")
        lines.append(f"- {self.suggest_concept(due_cards, pending_today, unresolved_today)}")

        return "\n".join(lines)

    @staticmethod
    def suggest_concept(due_cards, pending_today, unresolved_today) -> str:
        if due_cards:
            return due_cards[0].title
        if pending_today:
            return pending_today[0].get("related_note", "RAG")
        if unresolved_today:
            return unresolved_today[0].get("related_note", "RAG")
        return "RAG"
