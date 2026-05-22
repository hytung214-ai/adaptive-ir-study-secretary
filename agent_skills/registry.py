from __future__ import annotations

from dataclasses import asdict
from typing import Any

from agent_skills.base import AgentSkill, SkillContext, SkillInvocation, SkillResult
from agent_skills.concept import InspectConceptSkill
from agent_skills.indexing import RebuildRetrievalIndexSkill
from agent_skills.memory import (
    ListPendingUpdatesSkill,
    MarkPendingUpdateSkill,
    SaveMemoryIdeaSkill,
    SaveUnresolvedQuestionSkill,
)
from agent_skills.note_update import ApplyNoteUpdateSkill, PreviewNoteUpdateSkill, RollbackNoteSkill
from agent_skills.planning import BuildDailyPlanSkill
from agent_skills.retrieval import GenerateReviewQuestionsSkill, RetrieveAnswerSkill
from agent_skills.review import ClearDueReviewCardsSkill, ShowReviewPlanSkill
from agent_skills.shell import RunShellCommandSkill


def build_skill_registry() -> dict[str, AgentSkill]:
    skills: list[AgentSkill] = [
        RetrieveAnswerSkill(),
        SaveMemoryIdeaSkill(),
        SaveUnresolvedQuestionSkill(),
        ListPendingUpdatesSkill(),
        MarkPendingUpdateSkill(),
        PreviewNoteUpdateSkill(),
        ApplyNoteUpdateSkill(),
        RollbackNoteSkill(),
        BuildDailyPlanSkill(),
        ShowReviewPlanSkill(),
        ClearDueReviewCardsSkill(),
        InspectConceptSkill(),
        RebuildRetrievalIndexSkill(),
        GenerateReviewQuestionsSkill(),
        RunShellCommandSkill(),
    ]
    return {skill.spec.name: skill for skill in skills}


def run_skill(
    ctx: SkillContext,
    skills: dict[str, AgentSkill],
    name: str,
    args: dict[str, Any] | None = None,
) -> SkillResult:
    cleaned_name = name.strip()
    skill = skills.get(cleaned_name)
    if not skill:
        available = ", ".join(sorted(skills))
        raise ValueError(f"Unknown skill `{cleaned_name}`. Available skills: {available}")
    return skill.run(ctx, args or {})


def run_invocation(
    ctx: SkillContext,
    skills: dict[str, AgentSkill],
    invocation: SkillInvocation,
) -> SkillResult:
    return run_skill(ctx, skills, invocation.name, invocation.args)


def describe_skills(skills: dict[str, AgentSkill]) -> str:
    lines = ["Available skills:"]
    for name in sorted(skills):
        spec = skills[name].spec
        flags = []
        if spec.requires_answer_model:
            flags.append("requires answer model")
        if spec.requires_approval:
            flags.append("requires approval")
        suffix = f" ({', '.join(flags)})" if flags else ""
        fields = ", ".join(spec.input_fields) if spec.input_fields else "none"
        lines.append(f"- {spec.name}: {spec.description}{suffix} Inputs: {fields}.")
    return "\n".join(lines)


def serialize_skills(skills: dict[str, AgentSkill]) -> list[dict[str, Any]]:
    return [asdict(skills[name].spec) for name in sorted(skills)]
