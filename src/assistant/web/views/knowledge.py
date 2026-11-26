"""
Documents view: search the paragraphs with the three retrievers and read every paragraph of the knowledge base.
"""

import gradio as gr

from assistant.retrieval import METHODS
from assistant.service import Assistant
from assistant.web.components import paragraphs_html, view_head
from assistant.web.i18n import DEFAULT, Translator, both_plain, text


def build(assistant: Assistant, t: Translator) -> None:
    def search(query: str, method: str, top_k: int) -> str:
        if not query.strip():
            raise gr.Error(both_plain("error.query"))
        return paragraphs_html(assistant.retriever.search(query, top_k=int(top_k), method=method))

    with gr.Column(elem_id="view-knowledge", elem_classes=["view"]):
        gr.HTML(view_head("tab.knowledge", "lead.knowledge", paragraphs=len(assistant.knowledge)))
        with gr.Row():
            with gr.Column():
                query = t.bind(
                    gr.Textbox(label=text(DEFAULT, "knowledge.query"), value="Ile kosztuje akademik?"),
                    "knowledge.query",
                )
                method = t.bind(
                    gr.Radio(
                        list(METHODS),
                        value=assistant.settings.retrieval.get("method", "hybrid"),
                        label=text(DEFAULT, "knowledge.method"),
                    ),
                    "knowledge.method",
                )
                top_k = t.bind(
                    gr.Slider(1, 8, value=4, step=1, label=text(DEFAULT, "knowledge.count")), "knowledge.count"
                )
                button = t.bind(
                    gr.Button(text(DEFAULT, "knowledge.button"), variant="primary"), "knowledge.button", "value"
                )
                found = gr.HTML()
            with gr.Column():
                t.bind(gr.Markdown(text(DEFAULT, "knowledge.title")), "knowledge.title", "value")
                gr.HTML(paragraphs_html(assistant.knowledge.paragraphs))
        button.click(search, [query, method, top_k], found)
