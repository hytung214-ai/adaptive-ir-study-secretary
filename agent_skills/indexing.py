from __future__ import annotations

from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec


class RebuildRetrievalIndexSkill:
    spec = SkillSpec(
        name="rebuild_retrieval_index",
        description="Rebuild the local retrieval index across notes, sources, and memory.",
        input_fields=[],
        output="Indexed chunk count.",
        source="indexer",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        count = ctx.retriever.build_index()
        return SkillResult(f"Rebuilt local retrieval index with {count} chunks.", data={"chunk_count": count})
