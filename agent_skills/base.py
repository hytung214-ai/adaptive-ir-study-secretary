from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class SkillSpec:
    name: str
    description: str
    input_fields: list[str]
    output: str
    source: str
    requires_answer_model: bool = False
    requires_approval: bool = False


@dataclass(frozen=True)
class SkillInvocation:
    name: str
    args: dict[str, Any]


@dataclass
class SkillResult:
    text: str
    data: dict[str, Any] | None = None


@dataclass
class SkillContext:
    config: Any
    memory: Any
    pending_queue: Any
    retriever: Any
    review_scheduler: Any
    daily_planner: Any
    llm: Any
    note_updater: Any
    concept_graph: Any


class AgentSkill(Protocol):
    spec: SkillSpec

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        ...


def require_text(args: dict[str, Any], field: str) -> str:
    value = str(args.get(field, "")).strip()
    if not value:
        raise ValueError(f"Missing `{field}` for this skill.")
    return value


def require_approval(args: dict[str, Any]) -> None:
    if args.get("approved") is not True:
        raise PermissionError(
            "This skill requires approval. Pass `approved: true` after previewing the action."
        )
