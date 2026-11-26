"""
Image view: a photo or scan of a notice, a timetable or a poster, read by the vision model, and a question about it.
"""

from pathlib import Path

import gradio as gr

from assistant.config import ROOT
from assistant.service import Assistant
from assistant.web.components import answer_card, view_head
from assistant.web.i18n import DEFAULT, Translator, both_plain, hint, text


def build(assistant: Assistant, t: Translator) -> None:
    def respond(path: str | None, question: str) -> str:
        if not path:
            raise gr.Error(both_plain("error.image"))
        if not question.strip():
            raise gr.Error(both_plain("error.question"))
        return answer_card(assistant.image(Path(path), question))

    images = sorted(str(path) for path in (ROOT / "data" / "images").glob("*.png"))
    with gr.Column(elem_id="view-image", elem_classes=["view"]):
        gr.HTML(view_head("tab.image", "lead.image"))
        with gr.Row():
            with gr.Column():
                image = t.bind(gr.Image(type="filepath", label=text(DEFAULT, "image"), height=320), "image")
                question = t.bind(
                    gr.Textbox(label=text(DEFAULT, "image.question"), value="Co jest na tym obrazie?"), "image.question"
                )
                button = t.bind(
                    gr.Button(text(DEFAULT, "image.button"), variant="primary", size="lg"), "image.button", "value"
                )
                if images:
                    gr.Examples(images, inputs=image, label="Przykłady · Examples", examples_per_page=6)
            result = gr.HTML(hint("image.hint"))
        button.click(respond, [image, question], result)
