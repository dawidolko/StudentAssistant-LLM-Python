"""
Conversation about uploaded text files. The files go into the system prompt under their names, the model cites
the file behind each statement, and every question and answer stays in the history so follow-up questions work.
The session counts which files the answers cited, which is what /report and /chart write out.
"""

import re
from collections import Counter
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from assistant.llm import LLM
from assistant.prompts import files_messages
from assistant.report import save_chart_counts

COMMANDS = {
    "/report": "save a .txt report of the conversation",
    "/chart": "save an .svg chart of the cited files",
    "/save": "save the conversation as .txt",
    "/help": "list the commands",
    "/exit": "leave the chat",
}
CITATION = re.compile(r"\[([^\[\]]+\.(?:txt|md))\]")
LIMIT = 24000


class FileChat:
    def __init__(self, llm: LLM, files: list[Path]):
        self.llm = llm
        self.files = files
        self.history: list[dict] = []
        self.log: list[tuple[str, str]] = []
        self.citations: Counter = Counter()

    def context(self) -> str:
        parts, used = [], 0
        for path in self.files:
            text = path.read_text(encoding="utf-8").strip()
            room = LIMIT - used
            if room <= 0:
                break
            parts.append(f"=== {path.name} ===\n{text[:room]}")
            used += len(text)
        return "\n\n".join(parts)

    def ask(self, question: str) -> Iterator[str]:
        answer = ""
        for piece in self.llm.stream(files_messages(self.context(), self.history, question)):
            answer += piece
            yield piece
        names = {path.name for path in self.files}
        self.citations.update(name for name in set(CITATION.findall(answer)) if name in names)
        self.history += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        self.log += [("you", question), ("assistant", answer)]

    def report(self, path: Path) -> Path:
        lines = [
            "CHAT REPORT",
            "=" * 60,
            f"Model:      {self.llm.settings.chat_model}",
            f"Created:    {datetime.now():%Y-%m-%d %H:%M}",
            f"Files:      {', '.join(p.name for p in self.files)}",
            f"Questions:  {len(self.log) // 2}",
            "",
            "Files cited in answers",
            "-" * 60,
        ]
        lines += [f"  {name:<40}{self.citations.get(name, 0):>4}" for name in (p.name for p in self.files)]
        lines += ["", "Questions", "-" * 60]
        lines += [f"  {index}. {text}" for index, (who, text) in enumerate(self.log[::2], start=1)]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def chart(self, path: Path) -> Path:
        counts = {p.name: self.citations.get(p.name, 0) for p in self.files}
        return save_chart_counts(counts, path, "Files cited in the answers", "answers")

    def save_log(self, path: Path) -> Path:
        header = [f"Chat about {', '.join(p.name for p in self.files)}", f"Model: {self.llm.settings.chat_model}", ""]
        body = [f"{speaker.upper()}: {text}\n" for speaker, text in self.log]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(header + body), encoding="utf-8")
        return path
