from __future__ import annotations

from typing import Any

from agent_skills.base import SkillInvocation


def parse_cli_skill(command: str) -> SkillInvocation | None:
    lowered = command.lower().strip()
    if lowered.startswith("skill "):
        parts = command.split(maxsplit=2)
        if len(parts) < 2:
            raise ValueError("Please provide a skill name. Type `skills` to see available skills.")
        raw_arg = parts[2].strip() if len(parts) > 2 else ""
        return SkillInvocation(parts[1], parse_skill_args(parts[1], raw_arg))
    if lowered.startswith("run:") or lowered.startswith("cmd:"):
        return SkillInvocation("run_shell_command", {"command": command.split(":", 1)[1].strip()})
    if lowered.startswith("!"):
        return SkillInvocation("run_shell_command", {"command": command[1:].strip()})
    if lowered.startswith("mode "):
        mode, query = parse_mode_command(command)
        if mode and query:
            return SkillInvocation("retrieve_answer", {"query": query, "mode": mode})
    if lowered.startswith("ask:"):
        return SkillInvocation("retrieve_answer", {"query": command.split(":", 1)[1].strip()})
    if lowered.startswith("generate questions "):
        return SkillInvocation("generate_review_questions", {"target": command.split(maxsplit=2)[2]})
    if lowered.startswith("review questions "):
        return SkillInvocation("generate_review_questions", {"target": command.split(maxsplit=2)[2]})
    if lowered.startswith("idea:"):
        return SkillInvocation("save_memory_idea", {"idea": command.split(":", 1)[1].strip()})
    if lowered.startswith("unresolved:"):
        return SkillInvocation("save_unresolved_question", {"question": command.split(":", 1)[1].strip()})
    if lowered == "show pending":
        return SkillInvocation("list_pending_updates", {"include_all": False})
    if lowered == "show all pending":
        return SkillInvocation("list_pending_updates", {"include_all": True})
    if lowered.startswith("mark updated "):
        return SkillInvocation("mark_pending_update", {"id": command.split(maxsplit=2)[2], "status": "updated"})
    if lowered.startswith("ignore "):
        return SkillInvocation("mark_pending_update", {"id": command.split(maxsplit=1)[1], "status": "ignored"})
    if lowered.startswith("postpone "):
        return SkillInvocation("mark_pending_update", {"id": command.split(maxsplit=1)[1], "status": "postponed"})
    if lowered.startswith("preview update "):
        return SkillInvocation("preview_note_update", {"id": command.split(maxsplit=2)[2]})
    if lowered == "daily plan":
        return SkillInvocation("build_daily_plan", {})
    if lowered == "show reviews":
        return SkillInvocation("show_review_plan", {})
    if lowered.startswith("concept "):
        return SkillInvocation("inspect_concept", {"concept": command.split(maxsplit=1)[1]})
    if lowered == "reindex":
        return SkillInvocation("rebuild_retrieval_index", {})
    return None


def legacy_task_invocation(task: str, payload: dict[str, Any]) -> SkillInvocation | None:
    if task == "ask":
        return SkillInvocation(
            "retrieve_answer",
            {
                "query": str(payload.get("query", "")).strip(),
                "mode": str(payload.get("mode", "ask")).strip().lower(),
            },
        )
    if task == "idea":
        return SkillInvocation("save_memory_idea", {"idea": str(payload.get("idea", payload.get("text", ""))).strip()})
    if task == "unresolved":
        return SkillInvocation(
            "save_unresolved_question",
            {"question": str(payload.get("question", payload.get("text", ""))).strip()},
        )
    if task == "pending":
        return SkillInvocation("list_pending_updates", {"include_all": bool(payload.get("include_all", False))})
    if task == "preview_update":
        return SkillInvocation("preview_note_update", {"id": str(payload.get("id", payload.get("idea_id", ""))).strip()})
    if task == "apply_update":
        return SkillInvocation(
            "apply_note_update",
            {
                "id": str(payload.get("id", payload.get("idea_id", ""))).strip(),
                "approved": payload.get("approved") is True,
            },
        )
    if task == "rollback":
        return SkillInvocation(
            "rollback_note",
            {
                "note_path": str(payload.get("note_path", "")).strip(),
                "approved": payload.get("approved") is True,
            },
        )
    if task == "mark_pending":
        return SkillInvocation(
            "mark_pending_update",
            {
                "id": str(payload.get("id", payload.get("idea_id", ""))).strip(),
                "status": str(payload.get("status", "updated")).strip(),
            },
        )
    if task == "daily_plan":
        return SkillInvocation("build_daily_plan", {})
    if task == "reviews":
        return SkillInvocation("show_review_plan", {})
    if task == "concept":
        return SkillInvocation("inspect_concept", {"concept": str(payload.get("concept", "")).strip()})
    if task == "reindex":
        return SkillInvocation("rebuild_retrieval_index", {})
    if task in {"generate_questions", "review_questions"}:
        target = str(payload.get("target", payload.get("note", payload.get("concept", "")))).strip()
        return SkillInvocation("generate_review_questions", {"target": target})
    return None


def parse_mode_command(command: str) -> tuple[str, str]:
    raw = command.strip()
    if ":" not in raw:
        return "", ""
    prefix, query = raw.split(":", 1)
    parts = prefix.split(maxsplit=1)
    if len(parts) != 2 or parts[0].lower() != "mode":
        return "", ""
    return parts[1].strip().lower(), query.strip()


def parse_skill_args(skill_name: str, raw_arg: str) -> dict[str, object]:
    if not raw_arg:
        return {}
    if skill_name == "retrieve_answer":
        return {"query": raw_arg}
    if skill_name == "save_memory_idea":
        return {"idea": raw_arg}
    if skill_name == "save_unresolved_question":
        return {"question": raw_arg}
    if skill_name in {"preview_note_update", "apply_note_update"}:
        return {"id": raw_arg, "approved": False}
    if skill_name == "rollback_note":
        return {"note_path": raw_arg, "approved": False}
    if skill_name == "inspect_concept":
        return {"concept": raw_arg}
    if skill_name == "generate_review_questions":
        return {"target": raw_arg}
    if skill_name == "mark_pending_update":
        parts = raw_arg.split(maxsplit=1)
        return {"id": parts[0], "status": parts[1] if len(parts) > 1 else "updated"}
    if skill_name == "run_shell_command":
        return {"command": raw_arg}
    if skill_name == "clear_due_review_cards":
        return {"approved": raw_arg.strip().lower() in {"approved=true", "approve", "yes", "true"}}
    return {"text": raw_arg}
