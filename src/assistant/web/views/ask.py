"""
Ask view: a conversation in which every question is answered from the university documents (RAG) or by the model
alone. Citations in an answer become numbered footnotes and the cited paragraphs fold under "Sources" below it.
"""

import gradio as gr

from assistant.service import MODES, Assistant
from assistant.web.components import reply_html, view_head
from assistant.web.i18n import DEFAULT, Translator, both, both_plain, text

EXAMPLES = [
    "Do kiedy trwa sesja poprawkowa w semestrze zimowym?",
    "Ile kosztuje duplikat legitymacji studenckiej?",
    "Mam średnią 3,9. Czy dostanę stypendium rektora?",
    "Ile wynosi kaucja w akademiku?",
    "Kto jest obecnie rektorem Akademii Przykładowej?",
]


def build(assistant: Assistant, t: Translator) -> None:
    def respond(question: str, mode: str, history: list):
        if not question.strip():
            raise gr.Error(both_plain("error.question"))
        history = history + [{"role": "user", "content": question}]
        yield "", history + [{"role": "assistant", "content": '<p class="thinking">…</p>'}]
        answer = assistant.ask(question, mode)
        yield "", history + [{"role": "assistant", "content": reply_html(answer, assistant.knowledge)}]

    with gr.Column(elem_id="view-ask", elem_classes=["view"]):
        gr.HTML(view_head("tab.ask", "lead.ask"))
        chatbot = gr.Chatbot(
            show_label=False,
            height=640,
            elem_id="ask-chat",
            placeholder=f'<p class="chat-empty">{both("answer.hint")}</p>',
        )
        with gr.Row(elem_id="ask-input", equal_height=True):
            question = t.bind(
                gr.Textbox(
                    show_label=False,
                    lines=1,
                    scale=6,
                    placeholder=text(DEFAULT, "question.placeholder"),
                    elem_id="ask-box",
                ),
                "question.placeholder",
                "placeholder",
            )
            button = t.bind(gr.Button(text(DEFAULT, "ask.send"), variant="primary", scale=1), "ask.send", "value")
        mode = t.bind(gr.Radio(list(MODES), value="rag", label=text(DEFAULT, "mode")), "mode")
        gr.Examples(EXAMPLES, inputs=question, label="Przykłady · Examples")
    button.click(respond, [question, mode, chatbot], [question, chatbot])
    question.submit(respond, [question, mode, chatbot], [question, chatbot])
