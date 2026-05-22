from __future__ import annotations

from typing import Any

from agent import StudySecretaryAgent
from agent_skills import SkillInvocation, legacy_task_invocation, parse_cli_skill, serialize_skills
from agent_skills.registry import run_invocation
from agent_skills.router import decision_to_invocation, route_with_llm
from config import AppConfig
from renderer import render_obsidian_answer


def run_task(
    payload: dict[str, Any],
    agent: StudySecretaryAgent | None = None,
) -> dict[str, Any]:
    agent = agent or StudySecretaryAgent(AppConfig.load())
    task = str(payload.get("task", "")).strip().lower()

    try:
        if task == "skills":
            return {"status": "ok", "skills": serialize_skills(agent.skills)}
        if task == "agent":
            return agent_turn_response(agent, payload)
        if task == "skill":
            skill_name = str(payload.get("skill", payload.get("name", ""))).strip()
            if not skill_name:
                return error_response("Missing `skill` for skill task.")
            args = payload.get("args", {})
            if not isinstance(args, dict):
                return error_response("`args` must be an object.")
            result = agent.run_skill(skill_name, args)
            return skill_response(skill_name, result)

        invocation = legacy_task_invocation(task, payload)
        if invocation:
            result = run_invocation(agent.skill_context, agent.skills, invocation)
            response = legacy_task_response(task, result)
            if task == "ask" and str(payload.get("render_mode", "")).lower() in {
                "obsidian",
                "obsidian_markdown",
                "ui",
            }:
                data = result.data or {}
                response["rendered"] = render_obsidian_answer(
                    str(data.get("answer", result.text)),
                    data.get("_results", []),
                    data.get("_evidence_report", evidence_report_from_data(data)),
                )
            return response

        return error_response(f"Unsupported task `{task}`.")
    except PermissionError as exc:
        return {"status": "requires_approval", "message": str(exc)}
    except Exception as exc:  # Keep machine API stable for orchestrators.
        return error_response(str(exc))


def skill_response(skill_name: str, result) -> dict[str, Any]:
    response = {"status": "ok", "skill": skill_name, "result": result.text}
    if result.data is not None:
        data = dict(result.data)
        data.pop("_results", None)
        data.pop("_evidence_report", None)
        data.pop("evidence_text", None)
        response["data"] = data
    return response


def agent_turn_response(agent: StudySecretaryAgent, payload: dict[str, Any]) -> dict[str, Any]:
    text = str(payload.get("text", payload.get("query", payload.get("command", "")))).strip()
    if not text:
        return error_response("Missing `text` for agent task.")

    builtin = builtin_agent_response(agent, text)
    if builtin is not None:
        return builtin

    explicit_invocation = parse_cli_skill(text)
    if explicit_invocation:
        result = run_invocation(agent.skill_context, agent.skills, explicit_invocation)
        return skill_result_response(explicit_invocation.name, result, handled_by="explicit_skill")

    decision = route_with_llm(agent.llm, agent.skills, text)
    if decision:
        if decision.route == "clarify":
            return {
                "status": "clarify",
                "text": decision.message or "Can you clarify what you want me to do?",
                "answer": decision.message or "Can you clarify what you want me to do?",
                "handled_by": "llm_router",
            }
        invocation = decision_to_invocation(decision, text)
        if invocation:
            result = run_invocation(agent.skill_context, agent.skills, invocation)
            response = skill_result_response(invocation.name, result, handled_by="llm_router")
            response["route"] = {
                "type": decision.route,
                "skill": invocation.name,
                "confidence": decision.confidence,
            }
            return response

    result = run_invocation(
        agent.skill_context,
        agent.skills,
        SkillInvocation("retrieve_answer", {"query": text, "mode": str(payload.get("mode", "ask")).strip().lower()}),
    )
    legacy = legacy_task_response("ask", result)
    legacy["handled_by"] = "retrieve_answer"
    return legacy


def builtin_agent_response(agent: StudySecretaryAgent, text: str) -> dict[str, Any] | None:
    lowered = text.lower().strip()
    if lowered in {
        "exit",
        "quit",
        ":q",
        "back",
        "b",
        "cancel",
        "help",
        "?",
        "skills",
        "show skills",
        "llm status",
        "answer status",
        "retrieval status",
        "api setup",
        "api off",
        "answer setup",
        "answer off",
        "retrieval setup",
        "retrieval off",
    }:
        response = agent.handle(text)
        return {
            "status": "ok",
            "text": response.text,
            "answer": response.text,
            "should_exit": response.should_exit,
            "handled_by": "agent_builtin",
        }
    return None


def skill_result_response(skill_name: str, result, handled_by: str) -> dict[str, Any]:
    response = {
        "status": "ok",
        "text": result.text,
        "answer": result.text,
        "skill": skill_name,
        "handled_by": handled_by,
    }
    if result.data is not None:
        data = dict(result.data)
        data.pop("_results", None)
        data.pop("_evidence_report", None)
        data.pop("evidence_text", None)
        response["data"] = data
    return response


def legacy_task_response(task: str, result) -> dict[str, Any]:
    if task == "ask" and result.data:
        response = dict(result.data)
        response.pop("evidence_text", None)
        response.pop("_results", None)
        response.pop("_evidence_report", None)
        return response
    if task == "pending" and result.data is not None:
        return {"status": "ok", "items": result.data.get("items", []), "text": result.text}
    if task == "daily_plan":
        return {"status": "ok", "plan": result.text}
    if task == "reviews":
        return {"status": "ok", "reviews": result.text, "cards": (result.data or {}).get("cards", [])}
    if task == "concept":
        return {"status": "ok", "summary": result.text}
    if task in {"generate_questions", "review_questions"}:
        return {"status": "ok", "questions": result.text}
    return {"status": "ok", "message": result.text}


def error_response(message: str) -> dict[str, Any]:
    return {"status": "error", "error": message}


def evidence_report_from_data(data: dict[str, Any]):
    class Report:
        source_summary = data.get("evidence", {}).get("source_summary", "")
        conflict_notes = data.get("evidence", {}).get("conflict_notes", [])
        supplement_notes = data.get("evidence", {}).get("supplement_notes", [])
        items = []

    return Report()
