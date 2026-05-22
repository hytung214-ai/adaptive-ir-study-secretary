from __future__ import annotations

from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec, require_approval, require_text


class PreviewNoteUpdateSkill:
    spec = SkillSpec(
        name="preview_note_update",
        description="Generate a proposed Markdown diff for a pending idea without writing files.",
        input_fields=["id"],
        output="Unified diff preview.",
        source="note updater",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        item_id = require_text(args, "id")
        item = ctx.note_updater.find_pending_item(item_id, ctx.memory.load_pending_ideas())
        if not item:
            return SkillResult(f"Could not find pending item `{item_id}`.")
        note_path, _, _, diff = ctx.note_updater.propose_update_for_idea(item)
        return SkillResult(
            f"Proposed update for {note_path}:\n"
            f"{diff or '(No changes proposed.)'}\n\n"
            f"To apply it, run `update {item_id}`.",
            data={"note_path": note_path.as_posix(), "diff": diff},
        )


class ApplyNoteUpdateSkill:
    spec = SkillSpec(
        name="apply_note_update",
        description="Apply a proposed note update after approval and create a backup first.",
        input_fields=["id", "approved"],
        output="Backup path and update status.",
        source="note updater",
        requires_approval=True,
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        require_approval(args)
        item_id = require_text(args, "id")
        item = ctx.note_updater.find_pending_item(item_id, ctx.memory.load_pending_ideas())
        if not item:
            return SkillResult(f"Could not find pending item `{item_id}`.")
        note_path, _, updated, _ = ctx.note_updater.propose_update_for_idea(item)
        backup_path = ctx.note_updater.apply_update(note_path, updated)
        ctx.pending_queue.mark(item_id, "updated")
        ctx.retriever.build_index()
        return SkillResult(
            f"Backup created: {backup_path}\n"
            f"Note updated: {note_path}\n"
            f"Marked {item_id} as updated.\n"
            "Local retrieval index rebuilt.",
            data={"note_path": note_path.as_posix(), "backup_path": str(backup_path)},
        )


class RollbackNoteSkill:
    spec = SkillSpec(
        name="rollback_note",
        description="Roll back a note to its latest backup after approval.",
        input_fields=["note_path", "approved"],
        output="Rollback status.",
        source="backup manager",
        requires_approval=True,
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        require_approval(args)
        note_path = require_text(args, "note_path")
        try:
            backup_path = ctx.note_updater.backup_manager.rollback_latest(note_path)
        except FileNotFoundError as exc:
            return SkillResult(str(exc))
        ctx.retriever.build_index()
        return SkillResult(
            f"Rolled back {note_path}.\n"
            f"Current version was backed up to: {backup_path}\n"
            "Local retrieval index rebuilt.",
            data={"backup_path": str(backup_path)},
        )
