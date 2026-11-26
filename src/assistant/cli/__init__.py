"""
The `assistant` command. Commands are split by area into single (one question, an image, the console chat), files
(batch and the chat about files) and tools (check, evaluation, web app); views holds the Rich output.
"""

import typer

from assistant.cli import files, single, tools

app = typer.Typer(help="A Polish student assistant on Bielik (Ollama).", no_args_is_help=True, add_completion=False)

single.register(app)
files.register(app)
tools.register(app)


def main() -> None:
    app()
