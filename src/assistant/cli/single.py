"""
Commands for one question: ask (with or without the documents), image, and talk, the plain console chat with
history that grade 3.0 asks for.
"""

from pathlib import Path

import typer
from rich.markdown import Markdown
from rich.prompt import Prompt

from assistant.cli.views import answer_panel, console
from assistant.prompts import PERSONA
from assistant.service import Assistant

HELP = {
    "ask": "Answer one question from the university documents (RAG) or, with --mode plain, from the model alone.",
    "image": "Read a photo or scan with the vision model and answer a question about it.",
    "talk": "Plain console chat with Bielik, with history. Type /exit to leave.",
}


def ask(
    question: str = typer.Argument(..., help="The question, in Polish or English."),
    mode: str = typer.Option("rag", "--mode", "-m", help="rag or plain."),
) -> None:
    assistant = Assistant()
    console.print(answer_panel(assistant.ask(question, mode), assistant.knowledge))


def image(
    path: Path = typer.Argument(..., exists=True, dir_okay=False, help="A photo or scan of a notice or a timetable."),
    question: str = typer.Option("Co jest na tym obrazie?", "--question", "-q", help="The question about the image."),
) -> None:
    assistant = Assistant()
    console.print(answer_panel(assistant.image(path, question)))


def talk() -> None:
    assistant = Assistant()
    history = [{"role": "system", "content": PERSONA}]
    console.print(f"[bold]{assistant.settings.chat_model}[/] · /exit to leave")
    while True:
        question = Prompt.ask("[bold cyan]you[/]").strip()
        if question in ("/exit", "/quit"):
            break
        if not question:
            continue
        history.append({"role": "user", "content": question})
        answer = "".join(assistant.llm.stream(history))
        history.append({"role": "assistant", "content": answer})
        console.print("[bold magenta]bielik[/]")
        console.print(Markdown(answer))


def register(app: typer.Typer) -> None:
    for command in (ask, image, talk):
        app.command(help=HELP[command.__name__])(command)
