from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class NoteStore(ABC):
    @abstractmethod
    def list_notes(self) -> list[Path]:
        raise NotImplementedError

    @abstractmethod
    def read_note(self, path: str | Path) -> str:
        raise NotImplementedError

    @abstractmethod
    def write_note(self, path: str | Path, content: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def parse_metadata(self, content: str) -> dict[str, object]:
        raise NotImplementedError

    @abstractmethod
    def extract_links(self, content: str) -> list[str]:
        raise NotImplementedError
