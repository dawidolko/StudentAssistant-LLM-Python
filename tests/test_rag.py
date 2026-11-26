"""
Grounded answers: the schema limits the sources, and code withholds an answer that is unsupported or cites a
paragraph that was not retrieved.
"""

from assistant.rag import NOT_FOUND, ask_grounded, ask_plain
from assistant.retrieval import Retriever
from assistant.schema import GroundedReply, reply_schema
from tests.conftest import reply


def search(knowledge):
    return Retriever(knowledge.paragraphs)


def test_schema_allows_only_the_retrieved_paragraphs():
    assert reply_schema(["§3.2", "§1.2"])["properties"]["sources"]["items"]["enum"] == ["§3.2", "§1.2"]


def test_sources_are_tidied():
    assert GroundedReply(answer="a", sources=["3.2", "[§3.2]", "§1.1"], supported=True).sources == ["§3.2", "§1.1"]


def test_supported_answer_keeps_its_text_and_sources(fake_llm, knowledge):
    llm = fake_llm(reply())
    answer = ask_grounded(llm, search(knowledge), "Do kiedy trwa sesja poprawkowa w semestrze zimowym?", method="bm25")
    assert answer.supported and answer.sources == ["§3.2"] and "24 lutego" in answer.text
    assert llm.calls[0]["format"]["properties"]["sources"]["items"]["enum"] == answer.retrieved


def test_unsupported_answer_is_withheld(fake_llm, knowledge):
    answer = ask_grounded(fake_llm(reply(answer="Nie wiem", sources=[], supported=False)), search(knowledge), "rektor?")
    assert not answer.supported and answer.text == NOT_FOUND and answer.sources == []


def test_citation_of_a_paragraph_that_was_not_retrieved_is_withheld(fake_llm, knowledge):
    llm = fake_llm(reply(answer="Kaucja to 300 zł [§8.4].", sources=[]))
    answer = ask_grounded(llm, search(knowledge), "Do kiedy trwa sesja poprawkowa?", top_k=2, method="bm25")
    assert "§8.4" not in answer.retrieved
    assert not answer.supported and "§8.4" in answer.note


def test_invalid_json_is_retried_once(fake_llm, knowledge):
    llm = fake_llm("not json", reply())
    answer = ask_grounded(llm, search(knowledge), "Do kiedy trwa sesja poprawkowa w semestrze zimowym?", method="bm25")
    assert answer.supported and len(llm.calls) == 2


def test_two_invalid_answers_end_in_the_not_found_message(fake_llm, knowledge):
    answer = ask_grounded(fake_llm("{", "{}"), search(knowledge), "x", method="bm25")
    assert answer.text == NOT_FOUND and "invalid JSON" in answer.note


def test_plain_mode_sends_no_documents(fake_llm):
    llm = fake_llm("Około lutego.")
    answer = ask_plain(llm, "Kiedy jest sesja?")
    assert answer.mode == "plain" and "Fragmenty" not in llm.calls[0]["messages"][0]["content"]
