"""
Rich output of the CLI: the answer panel with its cited paragraphs, the batch table and a progress bar that any
loop can use. The console records its output, which is how the screenshots in the report are made.
"""

from rich.console import Console, Group
from rich.panel import Panel
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn
from rich.table import Table
from rich.text import Text

from assistant.knowledge import KnowledgeBase
from assistant.schema import Answer

console = Console(record=True, width=100)


def answer_panel(answer: Answer, knowledge: KnowledgeBase | None = None) -> Panel:
    parts = []
    if answer.read_text is not None:
        parts += [Text("read from the image", style="dim"), Text(answer.read_text, style="italic"), Text()]
    parts += [Text(answer.question, style="bold cyan"), Text(), Text(answer.text)]
    if answer.mode == "rag":
        parts.append(Text())
        if answer.sources and knowledge is not None:
            for source in answer.sources:
                paragraph = knowledge.get(source)
                parts.append(
                    Text.assemble((f"{source} ", "bold green"), (paragraph.title, "bold"), f"  · {paragraph.source}")
                )
        elif not answer.supported:
            parts.append(Text("no supporting paragraph: the answer was withheld", style="yellow"))
        parts.append(Text(f"retrieved: {', '.join(answer.retrieved)}", style="dim"))
    if answer.note:
        parts.append(Text(answer.note, style="yellow"))
    parts += [Text(), Text(f"{answer.model} · {answer.mode} · {answer.latency_s:.1f} s", style="dim")]
    style = "green" if answer.supported else "yellow"
    return Panel(Group(*parts), title="Student Assistant", border_style=style, expand=False, width=96)


def batch_table(table) -> Table:
    view = Table(header_style="bold")
    for column, width in (("file", 30), ("lang", 4), ("words", 5), ("summary", 44), ("s", 5)):
        view.add_column(column, max_width=width, overflow="fold")
    for row in table.itertuples():
        view.add_row(row.file, row.language, str(row.words), row.summary or "-", f"{row.seconds:.0f}")
    return view


def progress_bar(description: str):
    def track(items):
        items = list(items)
        with Progress(
            TextColumn(description),
            BarColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task(description, total=len(items))
            for item in items:
                yield item
                progress.advance(task)

    return track
