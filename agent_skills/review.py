from __future__ import annotations

from pathlib import Path
from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec


REVIEW_METADATA_FIELDS = {
    "last_reviewed",
    "familiarity",
    "difficulty",
    "importance",
    "review_count",
    "next_review",
}


class ShowReviewPlanSkill:
    spec = SkillSpec(
        name="show_review_plan",
        description="Show review cards that are due based on note metadata.",
        input_fields=[],
        output="Review card list.",
        source="review scheduler",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        cards = ctx.review_scheduler.due_cards()
        if not cards:
            return SkillResult("No review cards due today.", data={"cards": []})
        lines = ["Review cards due today:"]
        for card in cards:
            lines.append(
                f"- {card.title} ({card.path}) "
                f"next_review={card.next_review}, familiarity={card.familiarity}, "
                f"difficulty={card.difficulty}, importance={card.importance}"
            )
        return SkillResult("\n".join(lines), data={"cards": [card.__dict__ for card in cards]})


class ClearDueReviewCardsSkill:
    spec = SkillSpec(
        name="clear_due_review_cards",
        description="Remove review scheduling metadata from currently due review cards without deleting note files.",
        input_fields=["approved"],
        output="Preview or confirmation of cleared review cards.",
        source="review scheduler",
        requires_approval=True,
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        cards = ctx.review_scheduler.due_cards(limit=9999)
        if not cards:
            return SkillResult("No due review cards to clear.", data={"cleared": []})

        if args.get("approved") is not True:
            lines = [
                "This will clear review metadata from these due cards, but it will not delete note files:",
            ]
            lines.extend(f"- {card.title} ({card.path})" for card in cards)
            lines.append("")
            lines.append("Type `确认删除所有卡片` or `skill clear_due_review_cards approved=true` to confirm.")
            return SkillResult(lines_to_text(lines), data={"requires_approval": True, "cards": [card.__dict__ for card in cards]})

        cleared: list[dict[str, str]] = []
        for card in cards:
            path = Path(card.path)
            content = path.read_text(encoding="utf-8")
            updated = strip_review_metadata(content)
            if updated == content:
                continue
            ctx.note_updater.backup_manager.backup_note(path)
            path.write_text(updated, encoding="utf-8")
            cleared.append({"title": card.title, "path": card.path})

        if not cleared:
            return SkillResult("No review metadata needed clearing.", data={"cleared": []})

        lines = ["Cleared review metadata from due cards:"]
        lines.extend(f"- {item['title']} ({item['path']})" for item in cleared)
        return SkillResult(lines_to_text(lines), data={"cleared": cleared})


def strip_review_metadata(content: str) -> str:
    if not content.startswith("---\n"):
        return content
    end = content.find("\n---", 4)
    if end == -1:
        return content

    frontmatter = content[4:end].splitlines()
    body = content[end:]
    kept: list[str] = []
    skipping_list_for_removed_key = False

    for line in frontmatter:
        stripped = line.strip()
        if stripped.startswith("- ") and skipping_list_for_removed_key:
            continue
        skipping_list_for_removed_key = False

        if ":" in line and not stripped.startswith("- "):
            key = line.split(":", 1)[0].strip()
            if key in REVIEW_METADATA_FIELDS:
                skipping_list_for_removed_key = True
                continue
        kept.append(line)

    return "---\n" + "\n".join(kept).rstrip() + body


def lines_to_text(lines: list[str]) -> str:
    return "\n".join(lines)
