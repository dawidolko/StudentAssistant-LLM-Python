"""
Images, batch files and the chat about files.
"""

from assistant.batch import collect, detect_language, process_file
from assistant.chat import FileChat
from assistant.vision import ask_about_image, clean_text


def test_clean_text_drops_labels_and_repeated_lines():
    raw = "TEXT: OGŁOSZENIE\nOGŁOSZENIE\nTEXT: Sala A-101\nPICTURE: a red notice"
    assert clean_text(raw) == "OGŁOSZENIE\nSala A-101"


def test_image_answer_uses_the_text_read_from_the_image(fake_llm, tmp_path):
    image = tmp_path / "a.png"
    image.write_bytes(b"png")
    llm = fake_llm("TEXT: Egzamin 26 lutego\nPICTURE: notice", "Egzamin jest 26 lutego.")
    answer = ask_about_image(llm, image, "Kiedy egzamin?")
    assert answer.read_text == "Egzamin 26 lutego"
    assert "Egzamin 26 lutego" in llm.calls[0]["messages"][0]["content"]


def test_language_detection():
    assert detect_language("To jest ogłoszenie dla studentów i doktorantów na uczelni.") == "pl"
    assert detect_language("Welcome to the university, please activate your account first.") == "en"


def test_process_file_writes_a_summary_and_a_translation(fake_llm, tmp_path):
    source = tmp_path / "note.md"
    source.write_text("To jest notatka z wykładu o sieciach i protokołach.", encoding="utf-8")
    result = process_file(fake_llm("Krótkie streszczenie.", "This is a note."), source, tmp_path / "out")
    assert result.language == "pl" and result.translation_file == "note.en.md"
    assert (tmp_path / "out" / "note.summary.md").read_text(encoding="utf-8").startswith("Krótkie")


def test_collect_takes_only_text_files(tmp_path):
    for name in ("a.txt", "b.md", "c.pdf"):
        (tmp_path / name).write_text("x")
    assert [p.name for p in collect(tmp_path)] == ["a.txt", "b.md"]


def test_file_chat_counts_cited_files_and_writes_outputs(fake_llm, tmp_path):
    notice = tmp_path / "notice.txt"
    notice.write_text("Zapisy do 30 kwietnia.", encoding="utf-8")
    chat = FileChat(fake_llm("Zapisy trwają do 30 kwietnia [notice.txt].", "Tak [notice.txt]."), [notice])
    "".join(chat.ask("Do kiedy zapisy?"))
    "".join(chat.ask("A po angielsku?"))
    assert chat.citations["notice.txt"] == 2
    assert "Zapisy do 30 kwietnia" in chat.llm.calls[1]["messages"][0]["content"]
    assert chat.llm.calls[1]["messages"][-3]["content"] == "Do kiedy zapisy?"
    assert "notice.txt" in chat.report(tmp_path / "r.txt").read_text(encoding="utf-8")
    assert "<svg" in chat.chart(tmp_path / "c.svg").read_text(encoding="utf-8")
