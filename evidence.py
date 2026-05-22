from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re


@dataclass
class EvidenceItem:
    reference: str
    source_type: str
    score: float
    strength: str
    role: str


@dataclass
class SourceReport:
    source_summary: str
    conflict_notes: list[str]
    supplement_notes: list[str]
    items: list[EvidenceItem]

    def format(self) -> str:
        lines = [
            "Source notes:",
            f"- Source summary: {self.source_summary}",
            "- Relevance note: evidence strength reflects retrieval relevance, not factual correctness.",
        ]
        lines.append("- Conflict notes:")
        if self.conflict_notes:
            for note in self.conflict_notes:
                lines.append(f"  - {note}")
        else:
            lines.append("  - No obvious conflict detected across retrieved sources.")

        if self.supplement_notes:
            lines.append("- Supplement notes:")
            for note in self.supplement_notes:
                lines.append(f"  - {note}")

        lines.append("- Evidence used:")
        if not self.items:
            lines.append("  - No retrieved evidence.")
            return "\n".join(lines)
        for item in self.items:
            lines.append(
                f"  - {item.strength}: {item.role} -> {item.reference} "
                f"(score={item.score:.2f})"
            )
        return "\n".join(lines)


def build_evidence_report(results) -> SourceReport:
    items = [
        EvidenceItem(
            reference=item.reference,
            source_type=item.source_type,
            score=item.score,
            strength=evidence_strength(item.score),
            role=evidence_role(item.source_type),
        )
        for item in results
    ]
    if not items:
        return SourceReport(
            source_summary="No local context was retrieved.",
            conflict_notes=[],
            supplement_notes=[
                "Add relevant notes, source materials, or memory before relying on the answer."
            ],
            items=[],
        )

    source_counts = Counter(item.source_type for item in items)
    strength_counts = Counter(item.strength for item in items)
    return SourceReport(
        source_summary=source_summary(source_counts, strength_counts),
        conflict_notes=detect_potential_conflicts(results),
        supplement_notes=supplement_notes_for(source_counts, strength_counts),
        items=items,
    )


def evidence_strength(score: float) -> str:
    if score >= 0.65:
        return "strong"
    if score >= 0.30:
        return "medium"
    return "weak"


def evidence_role(source_type: str) -> str:
    roles = {
        "note": "core understanding",
        "source_material": "reference material",
        "memory": "recent supplement",
    }
    return roles.get(source_type, source_type.replace("_", " "))


def source_summary(source_counts: Counter, strength_counts: Counter) -> str:
    source_parts = []
    if source_counts["note"]:
        source_parts.append(f"{source_counts['note']} note result(s)")
    if source_counts["source_material"]:
        source_parts.append(f"{source_counts['source_material']} source-material result(s)")
    if source_counts["memory"]:
        source_parts.append(f"{source_counts['memory']} memory result(s)")

    strength_parts = []
    for label in ("strong", "medium", "weak"):
        if strength_counts[label]:
            strength_parts.append(f"{strength_counts[label]} {label}")
    return f"Retrieved {', '.join(source_parts)} with {', '.join(strength_parts)} evidence."


def supplement_notes_for(source_counts: Counter, strength_counts: Counter) -> list[str]:
    notes = []
    if source_counts["memory"]:
        notes.append("Memory results are treated as recent supplements, not stable references.")
    if source_counts["source_material"] == 0:
        notes.append("No course/source-material evidence was retrieved.")
    if source_counts["note"] == 0:
        notes.append("No personal note evidence was retrieved.")
    if strength_counts["strong"] == 0 and strength_counts["medium"] == 0:
        notes.append("All retrieved evidence is weak, so use the sources only as leads.")
    return notes


def detect_potential_conflicts(results) -> list[str]:
    claims = []
    for item in results:
        for sentence in claim_sentences(item.content):
            claims.append(
                {
                    "reference": item.reference,
                    "source_type": item.source_type,
                    "sentence": sentence,
                    "tokens": content_tokens(sentence),
                    "negated": has_negation(sentence),
                }
            )

    notes = []
    for left_index, left in enumerate(claims):
        for right in claims[left_index + 1 :]:
            if left["reference"] == right["reference"]:
                continue
            if not is_possible_conflict(left, right):
                continue
            notes.append(
                "Potential conflict between "
                f"{left['reference']} and {right['reference']}: "
                f"`{shorten(left['sentence'])}` vs `{shorten(right['sentence'])}`."
            )
            if len(notes) >= 3:
                return notes
    return notes


def claim_sentences(text: str) -> list[str]:
    text = re.sub(r"\A---\n.*?\n---\n\n?", " ", text, flags=re.DOTALL)
    parts = re.split(r"(?<=[.!?。！？])\s+|\n+", text)
    sentences = [part.strip() for part in parts if 20 <= len(part.strip()) <= 240]
    return sentences[:8]


def content_tokens(text: str) -> set[str]:
    lowered = text.lower()
    english = re.findall(r"[a-z0-9][a-z0-9_\-]*", lowered)
    chinese = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    tokens = set(english)
    for term in chinese:
        tokens.update(term[index : index + 2] for index in range(len(term) - 1))
    stopwords = {
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "into",
        "agent",
        "可以",
        "这个",
        "应该",
    }
    return {token for token in tokens if token not in stopwords and len(token) > 1}


def has_negation(text: str) -> bool:
    lowered = text.lower()
    markers = (
        " not ",
        " no ",
        " never ",
        " without ",
        "n't",
        "不是",
        "不能",
        "没有",
        "并非",
        "不会",
    )
    padded = f" {lowered} "
    return any(marker in padded or marker in text for marker in markers)


def is_possible_conflict(left: dict, right: dict) -> bool:
    overlap = left["tokens"] & right["tokens"]
    if len(overlap) < 3:
        return False
    if has_opposition_pair(left["sentence"], right["sentence"]):
        return True
    return False


def has_opposition_pair(left: str, right: str) -> bool:
    left_lower = left.lower()
    right_lower = right.lower()
    pairs = (
        ("required", "optional"),
        ("must", "may"),
        ("increase", "decrease"),
        ("better", "worse"),
        ("true", "false"),
        ("always", "never"),
        ("需要", "可选"),
        ("必须", "可以"),
        ("正确", "错误"),
        ("增加", "减少"),
    )
    return any(
        (first in left_lower and second in right_lower)
        or (second in left_lower and first in right_lower)
        for first, second in pairs
    )


def shorten(text: str, limit: int = 120) -> str:
    clean = " ".join(text.split())
    if len(clean) <= limit:
        return clean
    return f"{clean[: limit - 3]}..."
