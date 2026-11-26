"""
A scripted run of the plain console chat (`assistant talk`): the same system prompt and history, three turns where
the last one only makes sense with the history, written to examples/talk/talk_log.txt.
"""

from assistant.config import ROOT
from assistant.prompts import PERSONA
from assistant.service import Assistant

OUTPUT = ROOT / "examples" / "talk"
TURNS = [
    "Cześć! Jak mogę dobrze przygotować się do sesji egzaminacyjnej?",
    "A ile godzin dziennie powinienem się uczyć?",
    "Podsumuj to w trzech punktach.",
]


def main() -> None:
    assistant = Assistant()
    history = [{"role": "system", "content": PERSONA}]
    log = [f"Console chat with {assistant.settings.chat_model}", ""]
    for question in TURNS:
        history.append({"role": "user", "content": question})
        answer = "".join(assistant.llm.stream(history)).strip()
        history.append({"role": "assistant", "content": answer})
        log += [f"YOU: {question}", f"BIELIK: {answer}", ""]
        print(f"\nYOU: {question}\nBIELIK: {answer}")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "talk_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
