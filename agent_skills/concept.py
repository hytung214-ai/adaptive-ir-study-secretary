from __future__ import annotations

from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec, require_text


class InspectConceptSkill:
    spec = SkillSpec(
        name="inspect_concept",
        description="Inspect a concept's note path, tags, prerequisites, related concepts, and wikilinks.",
        input_fields=["concept"],
        output="Concept summary.",
        source="concept graph",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        concept = require_text(args, "concept")
        return SkillResult(ctx.concept_graph.describe(concept))
