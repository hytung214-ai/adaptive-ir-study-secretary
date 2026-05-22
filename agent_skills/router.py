from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from agent_skills.base import AgentSkill, SkillInvocation


ROUTER_SYSTEM_PROMPT = """You are an intent router for a local study-secretary agent.
Return only valid JSON. Do not include markdown or explanations.

Choose exactly one route:
{"route":"skill","skill":"skill_name","args":{...},"confidence":0.0}
{"route":"retrieve_answer","args":{"query":"original user request","mode":"ask"},"confidence":0.0}
{"route":"clarify","message":"short clarification question","confidence":0.0}

Rules:
- Use only skills from the provided skill list.
- If the user asks to execute an available action, choose the matching skill.
- If the user asks an information question, choose retrieve_answer.
- If required arguments are missing, choose clarify.
- For approval-required skills, set approved=true only when the user explicitly confirms the exact action.
- For dangerous or broad destructive requests, prefer approved=false or clarify.
- Preserve the user's language in clarification messages.
"""


@dataclass(frozen=True)
class RouteDecision:
    route: str
    skill: str = ""
    args: dict[str, Any] | None = None
    message: str = ""
    confidence: float = 0.0


def route_with_llm(
    llm: Any,
    skills: dict[str, AgentSkill],
    user_text: str,
) -> RouteDecision | None:
    if not getattr(llm, "is_configured", False):
        return None

    skill_list = [
        {
            "name": skill.spec.name,
            "description": skill.spec.description,
            "input_fields": skill.spec.input_fields,
            "requires_answer_model": skill.spec.requires_answer_model,
            "requires_approval": skill.spec.requires_approval,
        }
        for skill in skills.values()
    ]
    prompt = json.dumps(
        {
            "user_request": user_text,
            "skills": skill_list,
            "routing_notes": [
                "build_daily_plan is for today's study tasks or daily plans.",
                "show_review_plan is for review cards or what to review.",
                "clear_due_review_cards clears review metadata, not note files.",
                "run_shell_command is only for explicit requests to run a local command.",
            ],
        },
        ensure_ascii=False,
        indent=2,
    )
    raw = llm.generate(ROUTER_SYSTEM_PROMPT, prompt, temperature=0.0)
    data = parse_json_object(raw)
    if not data:
        return None

    decision = normalize_decision(data)
    if decision.route == "skill":
        if decision.skill not in skills:
            return None
        args = decision.args or {}
        spec = skills[decision.skill].spec
        if spec.requires_approval and args.get("approved") is True and not explicit_confirmation(user_text):
            args = dict(args)
            args["approved"] = False
            return RouteDecision("skill", decision.skill, args, decision.message, decision.confidence)
    return decision


def decision_to_invocation(decision: RouteDecision, user_text: str) -> SkillInvocation | None:
    if decision.route == "skill" and decision.skill:
        return SkillInvocation(decision.skill, decision.args or {})
    if decision.route == "retrieve_answer":
        args = decision.args or {}
        query = str(args.get("query") or user_text).strip()
        mode = str(args.get("mode") or "ask").strip().lower()
        return SkillInvocation("retrieve_answer", {"query": query, "mode": mode})
    return None


def parse_json_object(raw: str) -> dict[str, Any] | None:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text, flags=re.IGNORECASE).strip()
        text = re.sub(r"```$", "", text).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        parsed = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None


def normalize_decision(data: dict[str, Any]) -> RouteDecision:
    route = str(data.get("route", "")).strip().lower()
    skill = str(data.get("skill", data.get("name", ""))).strip()
    raw_args = data.get("args", {})
    args = raw_args if isinstance(raw_args, dict) else {}
    message = str(data.get("message", "")).strip()
    try:
        confidence = float(data.get("confidence", 0.0))
    except (TypeError, ValueError):
        confidence = 0.0
    if route not in {"skill", "retrieve_answer", "clarify"}:
        route = "retrieve_answer"
    return RouteDecision(route=route, skill=skill, args=args, message=message, confidence=confidence)


def explicit_confirmation(text: str) -> bool:
    lowered = text.lower()
    markers = (
        "confirm",
        "confirmed",
        "approve",
        "approved",
        "yes",
        "do it",
        "确认",
        "确定",
        "批准",
        "可以",
        "执行",
    )
    return any(marker in lowered for marker in markers)
