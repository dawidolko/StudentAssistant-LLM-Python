"""
Ask tab: one question answered from the university documents (RAG) or by the model alone, with examples to click.
"""

import gradio as gr

from assistant.service import MODES, Assistant
from assistant.web.components import answer_card
from assistant.web.i18n import DEFAULT, Translator, both_plain, hint, text

EXAMPLES = [
    "Do kiedy trwa sesja poprawkowa w semestrze zimowym?",
    "Ile kosztuje duplikat legitymacji studenckiej?",
    "Mam średnią 3,9. Czy dostanę stypendium rektora?",
    "Ile wynosi kaucja w akademiku?",
    "Kto jest obecnie rektorem Akademii Przykładowej?",
]


def build(assistant: Assistant, t: Translator) -> None:
    def respond(question: str, mode: str) -> str:
        if not question.strip():
            raise gr.Error(both_plain("error.question"))
        return answer_card(assistant.ask(question, mode), assistant.knowledge)

    with t.bind(gr.Tab(text(DEFAULT, "tab.ask")), "tab.ask"):
        with gr.Row():
            with gr.Column():
                question = t.bind_with(
                    gr.Textbox(
                        label=text(DEFAULT, "question"), lines=3, placeholder=text(DEFAULT, "question.placeholder")
                    ),
                    lambda lang: {"label": text(lang, "question"), "placeholder": text(lang, "question.placeholder")},
                )
                mode = t.bind(gr.Radio(list(MODES), value="rag", label=text(DEFAULT, "mode")), "mode")
                button = t.bind(gr.Button(text(DEFAULT, "ask"), variant="primary", size="lg"), "ask", "value")
                gr.Examples(EXAMPLES, inputs=question, label="Przykłady · Examples")
            result = gr.HTML(hint("answer.hint"))
        button.click(respond, [question, mode], result)
        question.submit(respond, [question, mode], result)
