"""
Scoring of the evaluation and the private download folders of the web app.
"""

import pandas as pd

from assistant.evaluate import declines, has_facts, score
from assistant.schema import Answer
from assistant.web.components import answer_card, private_folder, reply_html


def test_facts_survive_number_and_currency_formats():
    assert has_facts("Opłata wynosi 2 900 złotych.", "2900 zł")
    assert has_facts("średnia co najmniej 4,5", "4.5")
    assert has_facts("od 9.00 do 14.00", "9:00|14:00")
    assert has_facts("dwie nieobecności", "2/dwie")
    assert not has_facts("od 9:00 do 15:00", "9:00|14:00")


def test_refusals_are_recognised():
    assert declines("Nie mam informacji o rektorze.")
    assert not declines("Rektorem jest prof. Kowalski.")


def test_score_counts_facts_citations_and_refusals():
    table = pd.DataFrame(
        [
            {
                "in_scope": 1,
                "gold": "§3.2",
                "facts": "24 lutego",
                "answer": "od 24 lutego",
                "sources": "§3.2",
                "supported": True,
                "latency_s": 2.0,
            },
            {
                "in_scope": 1,
                "gold": "§8.4",
                "facts": "300 zł",
                "answer": "nie wiem",
                "sources": "",
                "supported": False,
                "latency_s": 2.0,
            },
            {
                "in_scope": 0,
                "gold": "",
                "facts": "",
                "answer": "brak",
                "sources": "",
                "supported": False,
                "latency_s": 1.0,
            },
        ]
    )
    result = score(table, "rag")
    assert result["fact_accuracy"] == 0.5 and result["correct_citation"] == 0.5
    assert result["declined_out_of_scope"] == 1.0 and result["declined_in_scope"] == 0.5


def test_answer_card_escapes_model_text(knowledge):
    answer = Answer(
        question="<b>q</b>",
        text="<script>x</script>",
        mode="rag",
        model="m",
        latency_s=1.0,
        sources=["§3.2"],
        retrieved=["§3.2"],
    )
    html = answer_card(answer, knowledge)
    assert "<script>" not in html and "&lt;script&gt;" in html and "§3.2 Terminy egzaminów" in html


def test_reply_turns_citations_into_numbered_footnotes(knowledge):
    answer = Answer(
        question="q",
        text="Sesja trwa do 2 marca [§3.2]. <b>x</b>",
        mode="rag",
        model="m",
        latency_s=1.0,
        sources=["§3.2"],
        retrieved=["§3.2"],
    )
    html = reply_html(answer, knowledge)
    assert '<sup class="fn">1</sup>' in html and "[§3.2]" not in html
    assert "<b>x</b>" not in html and "§3.2 Terminy egzaminów" in html


def test_every_web_request_gets_its_own_folder(tmp_path):
    first, second = private_folder(tmp_path), private_folder(tmp_path)
    assert first != second and first.parent == tmp_path / "web"
