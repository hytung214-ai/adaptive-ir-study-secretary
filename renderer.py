from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re
from urllib.parse import quote


@dataclass
class RenderedSource:
    id: str
    reference: str
    source_type: str
    file_path: str
    chunk_id: str
    score: float
    role: str
    strength: str
    markdown_link: str
    obsidian_uri: str
    preview: str


def render_obsidian_answer(answer: str, results, evidence_report) -> dict:
    sources = build_rendered_sources(results, evidence_report)
    markdown = attach_inline_citations(answer, sources)
    inline_notes = natural_source_notes(evidence_report)
    if inline_notes:
        markdown = f"{markdown}\n\n{inline_notes}"
    footnotes = [format_footnote(source) for source in sources]
    if footnotes:
        markdown = f"{markdown}\n\n" + "\n".join(footnotes)
    return {
        "answer_markdown": markdown,
        "footnotes": [asdict(source) for source in sources],
        "source_cards": [source_card(source) for source in sources],
    }


def build_rendered_sources(results, evidence_report) -> list[RenderedSource]:
    evidence_by_ref = {item.reference: item for item in evidence_report.items}
    rendered = []
    for index, result in enumerate(results, start=1):
        evidence = evidence_by_ref.get(result.reference)
        file_path = result.file_path
        rendered.append(
            RenderedSource(
                id=str(index),
                reference=result.reference,
                source_type=result.source_type,
                file_path=file_path,
                chunk_id=result.chunk_id,
                score=result.score,
                role=evidence.role if evidence else result.source_type,
                strength=evidence.strength if evidence else "unknown",
                markdown_link=markdown_link_for(file_path),
                obsidian_uri=obsidian_uri_for(file_path),
                preview=preview_text(result.content),
            )
        )
    return rendered


def attach_inline_citations(answer: str, sources: list[RenderedSource]) -> str:
    clean_answer = answer.strip()
    if not sources or not clean_answer:
        return clean_answer
    citation = "".join(f"[^{source.id}]" for source in sources[:3])
    paragraphs = clean_answer.split("\n\n")
    paragraphs[0] = f"{paragraphs[0]}{citation}"
    return "\n\n".join(paragraphs)


def natural_source_notes(evidence_report) -> str:
    sentences = []
    if evidence_report.conflict_notes:
        conflicts = " ".join(evidence_report.conflict_notes[:2])
        sentences.append(f"Potential source conflict to review: {conflicts}")
    if evidence_report.supplement_notes:
        supplements = " ".join(evidence_report.supplement_notes[:2])
        sentences.append(f"Source note: {supplements}")
    if not sentences:
        return ""
    return " ".join(sentences)


def format_footnote(source: RenderedSource) -> str:
    return (
        f"[^{source.id}]: [{source.reference}]({source.obsidian_uri}) "
        f"({source.role}, {source.strength}, score={source.score:.2f}). "
        f"{source.preview}"
    )


def source_card(source: RenderedSource) -> dict:
    return {
        "title": source.reference,
        "subtitle": f"{source.role} · {source.strength} · score={source.score:.2f}",
        "href": source.obsidian_uri,
        "markdown_link": source.markdown_link,
        "preview": source.preview,
    }


def markdown_link_for(file_path: str) -> str:
    path = Path(file_path)
    stem = path.stem
    if path.suffix.lower() == ".md":
        return f"[[{stem}]]"
    return file_path


def obsidian_uri_for(file_path: str) -> str:
    return f"obsidian://open?path={quote(file_path)}"


def preview_text(content: str, limit: int = 220) -> str:
    body = re.sub(r"\A---\n.*?\n---\n\n?", "", content, flags=re.DOTALL)
    clean = " ".join(body.split())
    if len(clean) <= limit:
        return clean
    return f"{clean[: limit - 3]}..."
