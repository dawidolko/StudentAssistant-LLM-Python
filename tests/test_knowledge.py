"""
Splitting the university documents into paragraphs and searching them.
"""

from assistant.knowledge import parse
from assistant.retrieval import Retriever, rrf, tokens


def test_every_paragraph_is_loaded_with_a_unique_id(knowledge):
    ids = [paragraph.id for paragraph in knowledge.paragraphs]
    assert len(ids) == 36 and len(set(ids)) == 36
    assert knowledge.get("§6.2").source == "FAQ dziekanatu Akademii Przykładowej"


def test_parse_takes_the_title_as_source_and_skips_text_outside_paragraphs():
    rules = parse("# Doc\nintro\n## §1 Part\nnote\n### §1.1 First\nline one\nline two\n## §2 Next\n", "file")
    assert [(r.id, r.title, r.text, r.source) for r in rules] == [("§1.1", "First", "line one line two", "Doc")]


def test_tokens_drop_polish_letters_and_cut_to_a_stem():
    assert tokens("Stypendium socjalne, zażółć") == ["stype", "socja", "zazol"]


def test_rrf_rewards_documents_found_by_both_rankings():
    assert rrf([[0, 1, 2], [2, 0, 1]])[0] == 0


def test_bm25_finds_the_dormitory_fees(knowledge):
    assert Retriever(knowledge.paragraphs).search("opłata za akademik pokój dwuosobowy", method="bm25")[0].id == "§8.2"
