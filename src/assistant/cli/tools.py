"""
Commands around the app: check the models, show the knowledge base, run the evaluation, start the web app.
"""

from pathlib import Path

import typer
from rich.table import Table

from assistant import evaluate as evaluation
from assistant.cli.views import console, progress_bar
from assistant.service import Assistant

HELP = {
    "check": "Check the connection to Ollama and that the models are pulled.",
    "knowledge": "List the paragraphs of the university documents, or search them with --query.",
    "evaluate": "Compare the retrievers and Bielik with and without RAG on data/questions.csv.",
    "web": "Start the web app (Gradio).",
}


def check() -> None:
    assistant = Assistant()
    settings = assistant.settings
    console.print(f"Ollama: [bold]{settings.ollama_host}[/]")
    try:
        available = assistant.llm.models()
    except Exception as problem:
        console.print(f"[red]cannot reach Ollama:[/] {problem}")
        raise typer.Exit(1) from problem
    missing = assistant.llm.missing_models()
    view = Table()
    for column in ("role", "model", "status"):
        view.add_column(column)
    for role, name in (
        ("chat", settings.chat_model),
        ("vision", settings.vision_model),
        ("embeddings", settings.embed_model),
    ):
        view.add_row(role, name, f"[red]missing: ollama pull {name}[/]" if name in missing else "[green]ready[/]")
    console.print(view)
    console.print(f"{len(available)} models available, knowledge: {len(assistant.knowledge)} paragraphs")
    if missing:
        raise typer.Exit(1)


def knowledge(
    query: str = typer.Option("", "--query", "-q", help="Search the paragraphs instead of listing them."),
    method: str = typer.Option("hybrid", "--method", help="bm25, dense or hybrid."),
) -> None:
    assistant = Assistant()
    paragraphs = assistant.retriever.search(query, top_k=5, method=method) if query else assistant.knowledge.paragraphs
    view = Table(header_style="bold")
    for column, width in (("id", 6), ("title", 30), ("source", 28), ("text", 60)):
        view.add_column(column, max_width=width, overflow="fold")
    for paragraph in paragraphs:
        view.add_row(paragraph.id, paragraph.title, paragraph.source, paragraph.text[:180])
    console.print(view)


def evaluate(
    output: Path = typer.Option(Path("examples/evaluation"), "--output", "-o", help="Folder for the results."),
    skip_llm: bool = typer.Option(False, help="Only the retrievers, no chat model calls."),
    rescore: bool = typer.Option(False, help="Score the saved answers again instead of asking the model."),
) -> None:
    console.print(evaluation.run(Assistant(), output, progress_bar("asking"), skip_llm, rescore))


def web(
    host: str = typer.Option("127.0.0.1", help="Address to listen on (0.0.0.0 in Docker)."),
    port: int = typer.Option(7880, help="Port of the web app."),
) -> None:
    from assistant.web import build, launch_options

    build().launch(server_name=host, server_port=port, **launch_options())


def register(app: typer.Typer) -> None:
    for command in (check, knowledge, evaluate, web):
        app.command(help=HELP[command.__name__])(command)
