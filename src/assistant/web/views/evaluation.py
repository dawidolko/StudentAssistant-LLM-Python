"""
Evaluation view: shows the results written by `assistant evaluate`.
"""

import gradio as gr

from assistant.config import ROOT
from assistant.service import Assistant
from assistant.web.components import view_head
from assistant.web.i18n import Translator, hint

FOLDER = ROOT / "examples" / "evaluation"


def build(assistant: Assistant, t: Translator) -> None:
    with gr.Column(elem_id="view-evaluation", elem_classes=["view"]):
        gr.HTML(view_head("tab.evaluation", "lead.evaluation"))
        summary = FOLDER / "evaluation.md"
        if not summary.exists():
            gr.HTML(hint("evaluation.empty"))
            return
        chart = FOLDER / "answers.svg"
        if chart.exists():
            gr.Image(str(chart), show_label=False, height=380)
        gr.Markdown(summary.read_text(encoding="utf-8"))
