"""
A scripted run of the chat about the sample files in data/documents, so the example conversation in examples/chat
comes from the real model and can be repeated. The third question is a follow-up that only makes sense with the
history.
"""

from assistant.batch import collect
from assistant.chat import FileChat
from assistant.config import ROOT
from assistant.service import Assistant

OUTPUT = ROOT / "examples" / "chat"
QUESTIONS = [
    "Do kiedy trwa rekrutacja na Erasmus+ i ile miejsc jest na studia za granicą?",
    "Jaki certyfikat językowy jest potrzebny?",
    "A kiedy będą wyniki?",
    "Kiedy jest kolokwium z sieci komputerowych i z czego?",
    "What should an international student do before classes start?",
]


def main() -> None:
    session = FileChat(Assistant().llm, collect(ROOT / "data" / "documents"))
    for question in QUESTIONS:
        print(f"\nYOU: {question}\nASSISTANT: ", end="", flush=True)
        for piece in session.ask(question):
            print(piece, end="", flush=True)
        print()
    for path in (
        session.report(OUTPUT / "report.txt"),
        session.chart(OUTPUT / "chart.svg"),
        session.save_log(OUTPUT / "chat_log.txt"),
    ):
        print(f"saved {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
