"""
Chat view: load text files, ask about them with streamed answers that cite the file, and save the report, the chart
and the chat log.
"""

from pathlib import Path

import gradio as gr

from assistant.chat import FileChat
from assistant.config import ROOT
from assistant.service import Assistant
from assistant.web.components import private_folder, view_head
from assistant.web.i18n import DEFAULT, Translator, both, both_plain, hint, text

QUESTIONS = [
    "Do kiedy trwa rekrutacja na Erasmus+ i ile wynosi stypendium?",
    "Kiedy jest kolokwium z sieci i z czego?",
    "What should an international student do before classes start?",
]


def build(assistant: Assistant, t: Translator) -> None:
    def load(paths: list[str] | None):
        if not paths:
            raise gr.Error(both_plain("error.files"))
        session = FileChat(assistant.llm, [Path(path) for path in paths])
        return session, [], f'<p class="status-line">{both("chat.status", count=len(paths))}</p>'

    def answer(question: str, history: list, session: FileChat | None):
        if session is None:
            raise gr.Error(both_plain("error.load"))
        history = history + [{"role": "user", "content": question}, {"role": "assistant", "content": ""}]
        for piece in session.ask(question):
            history[-1]["content"] += piece
            yield "", history

    def export(session: FileChat | None):
        if session is None:
            raise gr.Error(both_plain("error.load"))
        folder = private_folder(assistant.settings.output_dir)
        paths = (
            session.report(folder / "report.txt"),
            session.chart(folder / "chart.svg"),
            session.save_log(folder / "chat_log.txt"),
        )
        return gr.update(value=[str(path) for path in paths], visible=True)

    samples = sorted(str(p) for p in (ROOT / "data" / "documents").iterdir() if p.suffix in (".txt", ".md"))
    with gr.Column(elem_id="view-chat", elem_classes=["view"]):
        gr.HTML(view_head("tab.chat", "lead.chat"))
        session = gr.State(None)
        with gr.Row():
            with gr.Column(scale=1):
                upload = t.bind(
                    gr.File(
                        label=text(DEFAULT, "chat.files"),
                        file_count="multiple",
                        file_types=[".txt", ".md"],
                        value=samples,
                    ),
                    "chat.files",
                )
                load_button = t.bind(
                    gr.Button(text(DEFAULT, "chat.load"), variant="primary", size="lg"), "chat.load", "value"
                )
                status = gr.HTML(hint("chat.hint"))
                export_button = t.bind(gr.Button(text(DEFAULT, "chat.export")), "chat.export", "value")
                files = t.bind(
                    gr.File(label=text(DEFAULT, "chat.saved"), file_count="multiple", visible=False), "chat.saved"
                )
            with gr.Column(scale=2):
                chatbot = t.bind(gr.Chatbot(label=text(DEFAULT, "chat.conversation"), height=460), "chat.conversation")
                question = t.bind_with(
                    gr.Textbox(label=text(DEFAULT, "question"), placeholder=text(DEFAULT, "chat.placeholder")),
                    lambda lang: {"label": text(lang, "question"), "placeholder": text(lang, "chat.placeholder")},
                )
                gr.Examples(QUESTIONS, inputs=question, label="Przykłady · Examples")
        load_button.click(load, upload, [session, chatbot, status])
        question.submit(answer, [question, chatbot, session], [question, chatbot])
        export_button.click(export, session, files)
