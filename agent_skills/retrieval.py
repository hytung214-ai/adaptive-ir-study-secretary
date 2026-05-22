from __future__ import annotations

import re
from typing import Any

from agent_skills.base import SkillContext, SkillResult, SkillSpec, require_text
from evidence import build_evidence_report
from prompts import ANSWER_MODE_INSTRUCTIONS, RAG_SYSTEM_PROMPT, RAG_USER_PROMPT, REVIEW_QUESTION_PROMPT
from review_questions import read_card_content


class RetrieveAnswerSkill:
    spec = SkillSpec(
        name="retrieve_answer",
        description="Retrieve context from notes, source materials, and memory, then answer or preview grounded context.",
        input_fields=["query", "mode"],
        output="Grounded answer text with source references.",
        source="retriever + LLM",
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        query = require_text(args, "query")
        mode = normalize_answer_mode(str(args.get("mode", "ask")))
        if mode != "ask" and not ctx.llm.is_configured:
            return SkillResult(llm_required_message(f"`mode {mode}:`"))

        response = build_ask_response(ctx, query, mode)
        text = format_ask_response_text(response)
        return SkillResult(text=text, data=response)


class GenerateReviewQuestionsSkill:
    spec = SkillSpec(
        name="generate_review_questions",
        description="Generate review questions from a note or retrieved context.",
        input_fields=["target"],
        output="Generated review questions.",
        source="LLM",
        requires_answer_model=True,
    )

    def run(self, ctx: SkillContext, args: dict[str, Any]) -> SkillResult:
        target = require_text(args, "target")
        if not ctx.llm.is_configured:
            return SkillResult(llm_required_message("automatic review question generation"))

        card = read_card_content(target)
        source = target
        if card:
            source, content = card
        else:
            results = ctx.retriever.retrieve(target)
            if not results:
                return SkillResult(f"Could not find note or retrieval context for `{target}`.")
            content = format_context(results[:3])
            source = "retrieved context"

        prompt = REVIEW_QUESTION_PROMPT.format(content=strip_frontmatter(content).strip(), count=3)
        try:
            generated = ctx.llm.generate(RAG_SYSTEM_PROMPT, prompt)
            return SkillResult(f"Review questions for {source}:\n{generated}")
        except RuntimeError as exc:
            return SkillResult(f"Could not generate review questions because the LLM call failed: {exc}")


def build_ask_response(ctx: SkillContext, query: str, mode: str = "ask") -> dict[str, Any]:
    mode = normalize_answer_mode(mode)
    if mode != "ask" and not ctx.llm.is_configured:
        return {
            "status": "requires_answer_model",
            "answer": llm_required_message(f"`mode {mode}:`"),
            "mode": mode,
            "sources": [],
            "evidence": {
                "source_summary": "Answer mode was not run because no answer model is configured.",
                "conflict_notes": [],
                "supplement_notes": ["Run `answer setup` to enable this LLM-dependent feature."],
                "items": [],
            },
            "context": "",
            "sources_text": "- No sources retrieved because the mode requires an answer model.",
        }

    results = ctx.retriever.retrieve(query)
    context = format_context(results) if results else ""
    sources_text = format_sources(results)
    evidence_report = build_evidence_report(results)
    if results and ctx.llm.is_configured:
        answer_text = generate_answer(ctx, query, context, sources_text, mode)
    elif results:
        answer_text = (
            "Local retrieval preview, no answer model configured.\n"
            f"{context}\n\n"
            "To generate a polished answer, run `answer setup`, then ask again."
        )
    else:
        answer_text = "No local context was found yet. Add notes or sources, then ask again."

    return {
        "status": "ok",
        "answer": answer_text,
        "mode": mode,
        "sources": [
            {
                "source_type": item.source_type,
                "file_path": item.file_path,
                "chunk_id": item.chunk_id,
                "score": item.score,
            }
            for item in results
        ],
        "evidence": {
            "source_summary": evidence_report.source_summary,
            "conflict_notes": evidence_report.conflict_notes,
            "supplement_notes": evidence_report.supplement_notes,
            "items": [item.__dict__ for item in evidence_report.items],
        },
        "context": context,
        "sources_text": sources_text,
        "evidence_text": evidence_report.format(),
        "_results": results,
        "_evidence_report": evidence_report,
    }


def format_ask_response_text(response: dict[str, Any]) -> str:
    return (
        f"{response['answer']}\n\n"
        f"{response.get('evidence_text', source_report_text(response))}\n\n"
        f"Used context:\n{response['sources_text']}"
    )


def source_report_text(response: dict[str, Any]) -> str:
    evidence = response.get("evidence", {})
    lines = [
        "Source notes:",
        f"- Source summary: {evidence.get('source_summary', 'No local context was retrieved.')}",
        "- Relevance note: evidence strength reflects retrieval relevance, not factual correctness.",
    ]
    return "\n".join(lines)


def generate_answer(ctx: SkillContext, question: str, context: str, sources: str, mode: str = "ask") -> str:
    prompt = RAG_USER_PROMPT.format(
        question=question,
        context=context,
        sources=sources,
        mode_instruction=ANSWER_MODE_INSTRUCTIONS.get(mode, ANSWER_MODE_INSTRUCTIONS["ask"]),
    )
    try:
        return ctx.llm.generate(RAG_SYSTEM_PROMPT, prompt)
    except RuntimeError as exc:
        return (
            "The LLM API call failed, so here is the retrieved local context instead:\n"
            f"{context}\n\n"
            f"API error: {exc}"
        )


def format_context(results) -> str:
    blocks = []
    for item in results[:5]:
        content = strip_frontmatter(item.content).strip()
        label = source_label(item.file_path, item.chunk_id)
        blocks.append(
            f"[^{label}] {item.source_type}: {item.file_path} "
            f"(score={item.score:.2f})\n"
            f"{content}"
        )
    return "\n\n---\n\n".join(blocks)


def format_sources(results) -> str:
    if not results:
        return "- No sources found yet."
    lines = []
    for item in results:
        label = source_label(item.file_path, item.chunk_id)
        lines.append(
            f"- [^{label}] {item.file_path}#{item.chunk_id} "
            f"({item.source_type}, score={item.score:.2f})"
        )
    return "\n".join(lines)


def strip_frontmatter(content: str) -> str:
    return re.sub(r"\A---\n.*?\n---\n\n?", "", content, flags=re.DOTALL)


def source_label(file_path: str, chunk_id: str) -> str:
    stem = file_path.rsplit("/", maxsplit=1)[-1].rsplit(".", maxsplit=1)[0]
    safe_stem = re.sub(r"[^a-zA-Z0-9_-]+", "-", stem).strip("-")
    return f"{safe_stem}-{chunk_id}"


def normalize_answer_mode(mode: str) -> str:
    cleaned = mode.strip().lower()
    if cleaned in ANSWER_MODE_INSTRUCTIONS:
        return cleaned
    return "ask"


def llm_required_message(feature: str) -> str:
    return (
        f"{feature} requires an answer model.\n"
        "Run `answer setup` and choose an online LLM API or local Ollama LLM first.\n"
        "Without an answer model, this CLI still supports retrieval preview, source display, memory, pending queue, reviews, and daily planning."
    )
