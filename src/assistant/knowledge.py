"""
The university documents split into numbered paragraphs (### §X.Y headings). Each paragraph is one document for
retrieval and the unit an answer cites; its id is unique across all files because every file continues the
numbering of the previous one (the rules §1–§5, the dean's office §6, grants §7, the dormitory §8).
"""

import re
from dataclasses import dataclass
from pathlib import Path

HEADING = re.compile(r"^###\s+(§\d+\.\d+)\s+(.+)$")
TITLE = re.compile(r"^#\s+(.+)$")


@dataclass(frozen=True)
class Paragraph:
    id: str
    title: str
    text: str
    source: str

    def render(self) -> str:
        return f"[{self.id}] {self.title} ({self.source}): {self.text}"


class KnowledgeBase:
    def __init__(self, paragraphs: list[Paragraph]):
        self.paragraphs = paragraphs
        self.by_id = {paragraph.id: paragraph for paragraph in paragraphs}

    @classmethod
    def load(cls, folder: Path) -> "KnowledgeBase":
        paragraphs: list[Paragraph] = []
        for file in sorted(folder.glob("*.md")):
            paragraphs += parse(file.read_text(encoding="utf-8"), file.stem)
        return cls(paragraphs)

    def __len__(self) -> int:
        return len(self.paragraphs)

    def __contains__(self, paragraph_id: str | None) -> bool:
        return paragraph_id in self.by_id

    def get(self, paragraph_id: str) -> Paragraph:
        return self.by_id[paragraph_id]

    @property
    def sources(self) -> list[str]:
        return list(dict.fromkeys(paragraph.source for paragraph in self.paragraphs))


def parse(markdown: str, fallback_source: str) -> list[Paragraph]:
    paragraphs: list[Paragraph] = []
    source = fallback_source
    current: tuple[str, str] | None = None
    body: list[str] = []

    def close() -> None:
        if current:
            paragraphs.append(Paragraph(current[0], current[1], " ".join(body).strip(), source))

    for line in markdown.splitlines():
        stripped = line.strip()
        title = TITLE.match(stripped)
        heading = HEADING.match(stripped)
        if title and not paragraphs and current is None:
            source = title.group(1).strip()
        elif heading or stripped.startswith("## "):
            close()
            current = (heading.group(1), heading.group(2).strip()) if heading else None
            body = []
        elif current and stripped:
            body.append(stripped)
    close()
    return paragraphs
