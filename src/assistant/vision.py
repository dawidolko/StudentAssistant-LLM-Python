"""
Questions about an image: a photo or scan of a notice, a timetable or a poster. The vision model only writes out
the text it sees (small models repeat lines and labels, so the answer is cleaned), and the Polish chat model answers
the question from that text, so the answer keeps the language quality of Bielik.
"""

import re
import time
from pathlib import Path

from assistant.llm import LLM
from assistant.prompts import VISION_READ, image_messages
from assistant.schema import Answer

TEXT_PART = re.compile(r"TEXT:\s*(.*?)\s*(?:PICTURE:|$)", re.S)
LABEL = re.compile(r"^\s*(TEXT|PICTURE)\s*:\s*", re.I)


def clean_text(answer: str) -> str:
    match = TEXT_PART.search(answer)
    lines: list[str] = []
    for line in (match.group(1) if match else answer).splitlines():
        line = LABEL.sub("", line).strip().strip('"').strip("`")
        if line and (not lines or lines[-1].lower() != line.lower()):
            lines.append(line)
    return "\n".join(lines)


def read_image(llm: LLM, image: Path | bytes) -> str:
    return clean_text(llm.look(image, VISION_READ))


def ask_about_image(llm: LLM, image: Path | bytes, question: str) -> Answer:
    started = time.perf_counter()
    text = read_image(llm, image)
    reply = llm.chat(image_messages(question, text)).strip()
    return Answer(
        question=question,
        text=reply,
        mode="image",
        model=f"{llm.settings.vision_model} + {llm.settings.chat_model}",
        latency_s=time.perf_counter() - started,
        read_text=text,
    )
