"""
Batch work on a folder of .txt and .md files: a short summary of every file and a translation into the other
language (Polish to English, English to Polish), written next to each other in the output folder, plus one table
of what was done and how long it took. The language is guessed from Polish letters and common words, which is
enough for whole documents and needs no extra model.
"""

import re
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from assistant.llm import LLM
from assistant.prompts import SUMMARY, TRANSLATE

POLISH = re.compile(r"[ąćęłńóśźż]|\b(i|w|na|się|jest|nie|do|oraz|dla)\b", re.I)
SUFFIXES = (".txt", ".md")


@dataclass
class FileResult:
    file: str
    language: str
    words: int
    summary: str
    summary_file: str
    translation_file: str
    seconds: float


def detect_language(text: str) -> str:
    words = max(len(text.split()), 1)
    return "pl" if len(POLISH.findall(text)) / words > 0.08 else "en"


def collect(folder: Path) -> list[Path]:
    return sorted(path for path in folder.iterdir() if path.suffix.lower() in SUFFIXES and path.is_file())


def process_file(llm: LLM, path: Path, output: Path, summarise: bool = True, translate: bool = True) -> FileResult:
    started = time.perf_counter()
    text = path.read_text(encoding="utf-8")
    language = detect_language(text)
    target = "en" if language == "pl" else "pl"
    options = llm.settings.batch
    summary, summary_file, translation_file = "", "", ""
    output.mkdir(parents=True, exist_ok=True)
    if summarise:
        summary = llm.chat([{"role": "user", "content": SUMMARY.format(text=text)}], options=options).strip()
        summary_path = output / f"{path.stem}.summary.md"
        summary_path.write_text(summary + "\n", encoding="utf-8")
        summary_file = summary_path.name
    if translate:
        name = "angielski" if target == "en" else "polski"
        translation = llm.chat([{"role": "user", "content": TRANSLATE.format(target=name, text=text)}], options=options)
        translation_path = output / f"{path.stem}.{target}{path.suffix}"
        translation_path.write_text(translation.strip() + "\n", encoding="utf-8")
        translation_file = translation_path.name
    return FileResult(
        file=path.name,
        language=language,
        words=len(text.split()),
        summary=summary,
        summary_file=summary_file,
        translation_file=translation_file,
        seconds=round(time.perf_counter() - started, 1),
    )


def process_folder(
    llm: LLM,
    folder: Path,
    output: Path,
    summarise: bool = True,
    translate: bool = True,
    progress: Callable[[Iterable], Iterable] = iter,
) -> pd.DataFrame:
    results = [process_file(llm, path, output, summarise, translate) for path in progress(collect(folder))]
    table = pd.DataFrame([result.__dict__ for result in results])
    table.to_csv(output / "summary.csv", index=False)
    return table
