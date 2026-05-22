from __future__ import annotations

from dataclasses import dataclass

from adapters.markdown_note_store import MarkdownNoteStore


@dataclass
class ConceptNode:
    title: str
    path: str
    tags: list[str]
    prerequisites: list[str]
    related: list[str]
    links: list[str]


class ConceptGraph:
    def __init__(self, notes_dir: str = "notes") -> None:
        self.note_store = MarkdownNoteStore(notes_dir)
        self.nodes = self.build()

    def build(self) -> dict[str, ConceptNode]:
        nodes: dict[str, ConceptNode] = {}
        for path in self.note_store.list_notes():
            content = self.note_store.read_note(path)
            metadata = self.note_store.parse_metadata(content)
            title = str(metadata.get("title") or path.stem)
            node = ConceptNode(
                title=title,
                path=path.as_posix(),
                tags=as_list(metadata.get("tags")),
                prerequisites=as_list(metadata.get("prerequisites")),
                related=as_list(metadata.get("related")),
                links=self.note_store.extract_links(content),
            )
            nodes[title.lower()] = node
            nodes[path.stem.lower()] = node
        return nodes

    def prerequisites_for(self, concept: str) -> list[str]:
        node = self.nodes.get(concept.lower())
        return node.prerequisites if node else []

    def related_for(self, concept: str) -> list[str]:
        node = self.nodes.get(concept.lower())
        if not node:
            return []
        return sorted(set(node.related + node.links))

    def describe(self, concept: str) -> str:
        node = self.nodes.get(concept.lower())
        if not node:
            return f"No concept found for `{concept}`."
        lines = [f"Concept: {node.title}", f"Path: {node.path}"]
        lines.append(f"Tags: {', '.join(node.tags) if node.tags else 'None'}")
        lines.append(
            "Prerequisites: "
            + (", ".join(node.prerequisites) if node.prerequisites else "None")
        )
        lines.append("Related: " + (", ".join(self.related_for(concept)) or "None"))
        return "\n".join(lines)


def as_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    return [str(value)] if str(value).strip() else []
