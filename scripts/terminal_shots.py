"""
Screenshots for the report: runs CLI commands and renders their real output, and the key functions of the code, as
SVG terminal windows with Rich. The SVG files are then converted to PNG for LaTeX.
"""

import inspect
import io
import os
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

from rich.console import Console
from rich.syntax import Syntax
from rich.text import Text

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "report" / "svg"
WIDTH = 104
CODE_WIDTH = 122
CURSOR = re.compile(r"\x1b\[\d*[AKG]|\r|\x1b\[\?25[lh]")
PROGRESS = re.compile(r"processing files|asking")

COMMANDS = {
    "check": ["check"],
    "plain_session": ["ask", "Do kiedy trwa sesja poprawkowa w semestrze zimowym?", "--mode", "plain"],
    "rag_session": ["ask", "Do kiedy trwa sesja poprawkowa w semestrze zimowym?"],
    "rag_grant": ["ask", "Mam średnią 3,9. Czy dostanę stypendium za wyniki w nauce?"],
    "rag_out_of_scope": ["ask", "Kto jest obecnie rektorem Akademii Przykładowej?"],
    "knowledge_search": ["knowledge", "--query", "ile kosztuje akademik"],
    "image_notice": [
        "image",
        "data/images/ogloszenie_egzamin.png",
        "-q",
        "Kiedy i gdzie jest egzamin i do kiedy zapisy?",
    ],
    "image_timetable": [
        "image",
        "data/images/plan_zajec.png",
        "-q",
        "W które dni i w jakich salach mam sieci komputerowe?",
    ],
    "image_note": ["image", "data/images/notatka_odreczna.png", "-q", "Co mam zrobić jutro?"],
    "batch": ["batch", "data/documents", "-o", "examples/batch"],
}

CODE = {
    "code_settings": ("assistant.config", "load_settings"),
    "code_llm": ("assistant.llm", "LLM"),
    "code_schema": ("assistant.schema", "reply_schema"),
    "code_prompt": ("assistant.prompts", "grounded_messages"),
    "code_knowledge": ("assistant.knowledge", "parse"),
    "code_retrieval": ("assistant.retrieval", "Retriever"),
    "code_rag": ("assistant.rag", "ask_grounded"),
    "code_vision": ("assistant.vision", "ask_about_image"),
    "code_batch": ("assistant.batch", "process_file"),
    "code_chat": ("assistant.chat", "FileChat"),
    "code_talk": ("assistant.cli.single", "talk"),
}


def without_progress(output: str) -> str:
    output = CURSOR.sub("", output)
    return "\n".join(line for line in output.splitlines() if not PROGRESS.search(line))


def terminal(name: str, args: list[str]) -> None:
    env = {**os.environ, "COLUMNS": str(WIDTH), "FORCE_COLOR": "1", "TERM": "xterm-256color"}
    command = [str(Path(sys.executable).with_name("assistant")), *args]
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=True)
    console = Console(record=True, width=WIDTH, force_terminal=True, file=io.StringIO())
    console.print(Text("$ assistant " + " ".join(f'"{a}"' if " " in a else a for a in args), style="bold green"))
    console.print(Text.from_ansi(without_progress(result.stdout).rstrip()))
    console.save_svg(str(OUTPUT / f"{name}.svg"), title="terminal")


def code(name: str, module: str, attribute: str) -> None:
    source = inspect.getsource(getattr(import_module(module), attribute))
    console = Console(record=True, width=CODE_WIDTH, file=io.StringIO())
    console.print(Syntax(source, "python", theme="github-dark", line_numbers=False, word_wrap=True))
    console.save_svg(str(OUTPUT / f"{name}.svg"), title=f"src/{module.replace('.', '/')}.py")


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[1:])
    for name, (module, attribute) in CODE.items():
        if not wanted or name in wanted:
            code(name, module, attribute)
    for name, args in COMMANDS.items():
        if not wanted or name in wanted:
            print(f"running {name}", flush=True)
            terminal(name, args)


if __name__ == "__main__":
    main()
