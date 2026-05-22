from __future__ import annotations

from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec


class BuildDailyPlanSkill:
    spec = SkillSpec(
        name="build_daily_plan",
        description="Build a daily study plan from reviews, pending updates, unresolved questions, and concepts.",
        input_fields=[],
        output="Daily plan text.",
        source="planner",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        return SkillResult(ctx.daily_planner.build_plan())
