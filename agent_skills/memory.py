from __future__ import annotations

from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec, require_text


class SaveMemoryIdeaSkill:
    spec = SkillSpec(
        name="save_memory_idea",
        description="Save a temporary user idea into working memory and the pending update queue.",
        input_fields=["idea"],
        output="Pending idea id and suggested related note.",
        source="memory",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        idea = require_text(args, "idea")
        item = ctx.pending_queue.add_idea(idea)
        ctx.retriever.build_index()
        return SkillResult(
            f"Saved to pending queue: {item['id']}\n"
            f"Suggested related note: {item.get('related_note', 'notes/')}",
            data={"item": item},
        )


class SaveUnresolvedQuestionSkill:
    spec = SkillSpec(
        name="save_unresolved_question",
        description="Save a question the user has not fully understood yet.",
        input_fields=["question"],
        output="Unresolved question id.",
        source="memory",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        question = require_text(args, "question")
        item = ctx.memory.add_unresolved_question(question)
        ctx.retriever.build_index()
        return SkillResult(f"Saved unresolved question: {item['id']}", data={"item": item})


class ListPendingUpdatesSkill:
    spec = SkillSpec(
        name="list_pending_updates",
        description="List pending ideas that may need to be added to knowledge cards.",
        input_fields=["include_all"],
        output="Pending queue listing.",
        source="memory",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        include_all = bool(args.get("include_all", False))
        items = ctx.pending_queue.list_all() if include_all else ctx.pending_queue.list_pending()
        if not items:
            return SkillResult("No pending ideas.", data={"items": []})
        lines = ["Pending note updates:" if not include_all else "All pending queue items:"]
        for item in items:
            lines.append(
                f"{item['id']} -> {item.get('related_note', 'notes/')} "
                f"[{item.get('status', 'pending')}]\n  {item.get('idea', '')}"
            )
        return SkillResult("\n".join(lines), data={"items": items})


class MarkPendingUpdateSkill:
    spec = SkillSpec(
        name="mark_pending_update",
        description="Mark a pending idea as updated, ignored, or postponed.",
        input_fields=["id", "status"],
        output="Status update message.",
        source="memory",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        item_id = require_text(args, "id")
        status = str(args.get("status", "updated")).strip()
        if ctx.pending_queue.mark(item_id, status):
            ctx.retriever.build_index()
            return SkillResult(f"Marked {item_id} as {status}.")
        return SkillResult(f"Could not find pending item `{item_id}`.")
