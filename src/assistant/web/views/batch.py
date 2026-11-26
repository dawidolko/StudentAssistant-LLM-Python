"""
Batch view: upload text files, get a summary and a translation of each, a table and the files to download.
"""

import shutil
from pathlib import Path

import gradio as gr

from assistant.batch import process_folder
from assistant.config import ROOT
from assistant.service import Assistant
from assistant.web.components import private_folder, tiles, view_head
from assistant.web.i18n import DEFAULT, Translator, both_plain, hint, text

COLUMNS = ["file", "language", "words", "summary", "seconds"]


def build(assistant: Assistant, t: Translator) -> None:
    def run(paths: list[str] | None, summarise: bool, translate: bool, progress=gr.Progress()):
        if not paths:
            raise gr.Error(both_plain("error.files"))
        folder = private_folder(assistant.settings.output_dir)
        source = folder / "input"
        source.mkdir()
        for path in paths:
            shutil.copy(path, source / Path(path).name)
        output = folder / "output"
        table = process_folder(assistant.llm, source, output, summarise, translate, progress.tqdm)
        files = sorted(str(path) for path in output.iterdir())
        stats = [
            ("tile.files", len(table)),
            ("tile.words", int(table["words"].sum())),
            ("tile.seconds", f"{table['seconds'].sum():.0f}"),
        ]
        return (
            tiles(stats),
            gr.update(value=table[COLUMNS], visible=True),
            gr.update(value=files, visible=True),
        )

    samples = sorted(str(p) for p in (ROOT / "data" / "documents").iterdir() if p.suffix in (".txt", ".md"))
    with gr.Column(elem_id="view-batch", elem_classes=["view"]):
        gr.HTML(view_head("tab.batch", "lead.batch"))
        with gr.Row(equal_height=False):
            with gr.Column(scale=1, min_width=300):
                upload = t.bind(
                    gr.File(
                        label=text(DEFAULT, "batch.folder"),
                        file_count="multiple",
                        file_types=[".txt", ".md"],
                        value=samples,
                    ),
                    "batch.folder",
                )
                summarise = t.bind(gr.Checkbox(value=True, label=text(DEFAULT, "batch.summarise")), "batch.summarise")
                translate = t.bind(gr.Checkbox(value=True, label=text(DEFAULT, "batch.translate")), "batch.translate")
                button = t.bind(
                    gr.Button(text(DEFAULT, "batch.button"), variant="primary", size="lg"), "batch.button", "value"
                )
                files = t.bind(
                    gr.File(label=text(DEFAULT, "batch.files"), file_count="multiple", visible=False), "batch.files"
                )
            with gr.Column(scale=2):
                summary = gr.HTML(hint("batch.hint"))
                table = t.bind(
                    gr.Dataframe(
                        label=text(DEFAULT, "batch.table"),
                        wrap=True,
                        visible=False,
                        elem_id="batch-table",
                        column_widths=["22%", "8%", "8%", "54%", "8%"],
                    ),
                    "batch.table",
                )
        button.click(run, [upload, summarise, translate], [summary, table, files])
