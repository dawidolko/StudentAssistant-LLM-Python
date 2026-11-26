"""
Commands for files: batch (summaries and translations of a whole folder) and chat (questions about uploaded text
files, with /report, /chart, /save and /exit).
"""

from pathlib import Path

import typer
from rich.markdown import Markdown
from rich.prompt import Prompt

from assistant.batch import collect, process_folder
from assistant.chat import COMMANDS, FileChat
from assistant.cli.views import batch_table, console, progress_bar
from assistant.service import Assistant

HELP = {
    "batch": "Summarise and translate (PL <-> EN) every .txt and .md file in a folder.",
    "chat": "Talk about text files: answers cite the file. Commands: /report /chart /save /exit.",
}


def batch(
    folder: Path = typer.Argument(..., exists=True, file_okay=False, help="Folder with .txt and .md files."),
    output: Path = typer.Option(Path("out/batch"), "--output", "-o", help="Where to write the results."),
    summarise: bool = typer.Option(True, help="Write a summary of every file."),
    translate: bool = typer.Option(True, help="Write a translation of every file into the other language."),
) -> None:
    assistant = Assistant()
    table = process_folder(assistant.llm, folder, output, summarise, translate, progress_bar("processing files"))
    console.print(batch_table(table))
    console.print(f"[green]saved[/] {output} ({len(table)} files, {table['seconds'].sum():.0f} s in total)")


def chat(
    files: list[Path] = typer.Argument(..., exists=True, help="One or more .txt or .md files, or a folder."),
    output: Path = typer.Option(Path("out/chat"), "--output", "-o", help="Where /report, /chart and /save write."),
) -> None:
    paths = [p for item in files for p in (collect(item) if item.is_dir() else [item])]
    session = FileChat(Assistant().llm, paths)
    console.print(f"[bold]{len(paths)}[/] files loaded. Commands: {', '.join(COMMANDS)}")
    while True:
        question = Prompt.ask("[bold cyan]you[/]").strip()
        if not question:
            continue
        if question in ("/exit", "/quit"):
            console.print(f"[green]saved[/] {session.save_log(output / 'chat_log.txt')}")
            break
        if question == "/help":
            for name, about in COMMANDS.items():
                console.print(f"  [cyan]{name}[/] {about}")
        elif question == "/report":
            console.print(f"[green]saved[/] {session.report(output / 'report.txt')}")
        elif question == "/chart":
            console.print(f"[green]saved[/] {session.chart(output / 'chart.svg')}")
        elif question == "/save":
            console.print(f"[green]saved[/] {session.save_log(output / 'chat_log.txt')}")
        else:
            answer = "".join(session.ask(question))
            console.print("[bold magenta]assistant[/]")
            console.print(Markdown(answer))


def register(app: typer.Typer) -> None:
    for command in (batch, chat):
        app.command(help=HELP[command.__name__])(command)
