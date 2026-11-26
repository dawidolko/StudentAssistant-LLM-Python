"""
Answers grounded in the university documents. The retrieved paragraphs go into the prompt and also become the only
allowed values of `sources` in the schema. The reply is then checked again in code: a citation in the text that is
not among the sources, or an answer marked unsupported, never reaches the student as a confident answer.
"""

import json
import re
import time

from pydantic import ValidationError

from assistant.knowledge import KnowledgeBase
from assistant.llm import LLM
from assistant.prompts import grounded_messages, plain_messages
from assistant.retrieval import Retriever
from assistant.schema import Answer, GroundedReply, reply_schema

CITATION = re.compile(r"\[(§\d+\.\d+)\]")
NOT_FOUND = "W dokumentach uczelni nie znalazłem odpowiedzi na to pytanie. Zapytaj w dziekanacie."


def ask_grounded(llm: LLM, retriever: Retriever, question: str, top_k: int = 4, method: str = "hybrid") -> Answer:
    started = time.perf_counter()
    found = retriever.search(question, top_k=top_k, method=method)
    context = "\n".join(paragraph.render() for paragraph in found)
    allowed = [paragraph.id for paragraph in found]
    reply, note = None, None
    for attempt in range(2):
        raw = llm.chat(grounded_messages(question, context), format=reply_schema(allowed))
        try:
            reply = GroundedReply.model_validate(json.loads(raw))
            break
        except (json.JSONDecodeError, ValidationError) as problem:
            note = f"invalid JSON after {attempt + 1} attempts: {str(problem).splitlines()[0]}"
    text, sources, supported = NOT_FOUND, [], False
    if reply is not None:
        note = None
        cited = CITATION.findall(reply.answer)
        stray = [item for item in cited if item not in allowed]
        sources = [item for item in dict.fromkeys(reply.sources + cited) if item in allowed]
        supported = reply.supported and bool(sources) and not stray
        if stray:
            note = f"the model cited {', '.join(stray)}, which was not retrieved"
        text = reply.answer if supported else NOT_FOUND
    return Answer(
        question=question,
        text=text,
        mode="rag",
        model=llm.settings.chat_model,
        latency_s=time.perf_counter() - started,
        sources=sources if supported else [],
        retrieved=allowed,
        supported=supported,
        note=note,
    )


def ask_plain(llm: LLM, question: str) -> Answer:
    started = time.perf_counter()
    text = llm.chat(plain_messages(question)).strip()
    return Answer(
        question=question,
        text=text,
        mode="plain",
        model=llm.settings.chat_model,
        latency_s=time.perf_counter() - started,
    )


def cited_paragraphs(knowledge: KnowledgeBase, answer: Answer) -> list:
    return [knowledge.get(item) for item in answer.sources if item in knowledge]
